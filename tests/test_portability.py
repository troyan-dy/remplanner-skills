"""Проверки поставки и обновления без сети и установленных агентов."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SETUP = ROOT / "skills" / "setup-remplanner-skills"
INIT = SETUP / "scripts" / "init_project.py"
TOOLS = SETUP / "toolkit"
SKILLS = {p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")}


def read(path):
    return path.read_text(encoding="utf-8")


class PackageTests(unittest.TestCase):
    def test_manifests(self):
        plugin = json.loads(read(ROOT / "plugin.json"))
        claude = json.loads(read(ROOT / ".claude-plugin/plugin.json"))
        self.assertEqual(plugin["$schema"], "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json")
        self.assertEqual(plugin["version"], claude["version"])
        self.assertEqual(plugin["version"], read(TOOLS / "VERSION").strip())
        self.assertEqual(plugin["name"], claude["name"])
        self.assertCountEqual(claude["skills"], [f"./skills/{name}" for name in SKILLS])
        for folder in (".claude-plugin", ".agents/plugins"):
            market = json.loads(read(ROOT / folder / "marketplace.json"))
            entry, = market["plugins"]
            self.assertEqual(market["name"], plugin["name"])
            self.assertEqual(entry["name"], plugin["name"])
            source = entry["source"]
            self.assertEqual(source if isinstance(source, str) else source["path"], "./")

    def test_skill_names_and_invocation(self):
        for name in SKILLS:
            with self.subTest(skill=name):
                folder = ROOT / "skills" / name
                header = read(folder / "SKILL.md").split("---\n")[1]
                self.assertIn(f"name: {name}\n", header)
                self.assertIn("description: ", header)
                policy = folder / "agents/openai.yaml"
                explicit = policy.exists() and "allow_implicit_invocation: false" in read(policy)
                self.assertEqual(explicit, "disable-model-invocation: true" in header)
                self.assertIn(f"(skills/{name}/SKILL.md)", read(ROOT / "README.md"))


class ProjectTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.flat = self.base / "Папка квартиры"
        self.flat.mkdir()

    def command(self, *args, ok=True, **env):
        result = subprocess.run([sys.executable, "-X", "utf8", *args], cwd=self.flat,
                                capture_output=True, encoding="utf-8", env={**os.environ, **env})
        self.assertEqual(result.returncode == 0, ok, result.stderr + result.stdout)
        return result.stdout

    def test_offline_bundle(self):
        self.command(INIT, ".", "--with-skills")
        self.command(INIT, ".", "--with-skills")
        local = self.flat / ".agents/skills"
        self.assertEqual({p.parent.name for p in local.glob("*/SKILL.md")}, SKILLS)
        self.assertTrue((local / "trace-bti/BTI-READING.md").is_file())
        self.assertFalse((local / "setup-remplanner-skills/toolkit/catalog").exists())
        self.assertEqual(read(self.flat / "CLAUDE.md").strip(), "@AGENTS.md")
        self.assertIn("## Планировка", read(self.flat / "AGENTS.md"))
        self.assertFalse((self.flat / "tools/catalog/remplanner_catalog.json").exists())
        self.assertIn("selftest: ok", self.command("tools/selftest.py", PYTHONIOENCODING="cp1251"))

    def test_standalone_skill_and_update(self):
        # Установка отдельной папки скила без манифестов обоих клиентов.
        skill = self.base / "setup-remplanner-skills"
        shutil.copytree(SETUP, skill, ignore=shutil.ignore_patterns("catalog", "__pycache__"))
        init = skill / "scripts/init_project.py"
        self.command(init, ".")
        files = ["REQUIREMENTS.md", "rules.json", "tools/catalog/confirmed.json",
                 "tools/catalog/remplanner_catalog.json", "plan/as_is.json", "src/as_is.py",
                 "concepts/draft.json", "screenshots/as_is.png", ".gitignore"]
        for path in files:
            (self.flat / path).write_bytes(b"custom")
        (self.flat / "tools/VERSION").write_bytes(b"0.1.0")
        self.command(init, ".")
        self.assertEqual(read(self.flat / "tools/VERSION"), read(TOOLS / "VERSION"))
        for path in files:
            self.assertEqual((self.flat / path).read_bytes(), b"custom", path)
        self.assertEqual(read(self.flat / "AGENTS.md").count("## Планировка"), 1)
        self.assertEqual(read(self.flat / "CLAUDE.md").count("@AGENTS.md"), 1)

    def test_legacy_claude_project(self):
        original = "# Проект\n\n## Планировка\nМои правила\n\n## Другие инструкции\n"
        (self.flat / "CLAUDE.md").write_text(original, encoding="utf-8")
        (self.flat / "AGENTS.md").write_bytes(b"# Existing")
        self.command(INIT, ".")
        self.command(INIT, ".")
        self.assertEqual(read(self.flat / "CLAUDE.md"), original)
        agents = read(self.flat / "AGENTS.md")
        self.assertTrue(agents.startswith("# Existing"))
        self.assertEqual(agents.count("CLAUDE.md"), 1)
        self.assertNotIn("## Планировка", agents)

    def test_unknown_tools(self):
        (self.flat / "tools").mkdir()
        target = self.flat / "tools/VERSION"
        target.write_bytes(b"custom")
        self.command(INIT, ".", ok=False)
        self.assertEqual(target.read_bytes(), b"custom")
        self.assertFalse((self.flat / "AGENTS.md").exists())

    def test_existing_unrelated_skill(self):
        skill = self.flat / ".agents/skills/check-plan/SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_bytes(b"custom")
        self.command(INIT, ".", "--with-skills", ok=False)
        self.assertEqual(skill.read_bytes(), b"custom")
        self.assertFalse((self.flat / "tools").exists())

    def test_screenshots(self):
        tool = TOOLS / "save_shots.py"
        png = ROOT / "docs/social-preview.png"
        dest = self.flat / "screenshots/a.png"
        self.command(tool, "--source", png, dest, PYTHONIOENCODING="cp1251")
        self.assertEqual(dest.read_bytes(), png.read_bytes())
        self.command(tool, "--source", ROOT / "README.md", dest, ok=False)
        self.assertEqual(dest.read_bytes(), png.read_bytes())
        chrome = self.base / "claude-chrome-screenshots-test"
        chrome.mkdir()
        shutil.copyfile(png, chrome / "shot.png")
        self.command(tool, "screenshots/b.png", TMPDIR=str(self.base), TMP=str(self.base), TEMP=str(self.base))
        self.assertEqual((self.flat / "screenshots/b.png").read_bytes(), png.read_bytes())
