#!/usr/bin/env python3
"""Подготовить или обновить папку квартиры без сети, Git и привязки к клиенту."""

import argparse
import json
import re
import shutil
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
TEMPLATES = SKILL / "templates"
TOOLS = SKILL / "toolkit"
IGNORE = shutil.ignore_patterns("catalog", "__pycache__", "*.pyc", ".DS_Store", ".git")


def append(path, text):
    with path.open("a", encoding="utf-8") as file:
        if file.tell():
            file.write("\n\n")
        file.write(text.rstrip() + "\n")


def instructions(root):
    """Один блок на проект. Существующий текст, включая правки жильцов, сохраняем."""
    agents, claude = root / "AGENTS.md", root / "CLAUDE.md"
    a, c = (p.read_text(encoding="utf-8-sig") if p.exists() else "" for p in (agents, claude))
    heading = re.compile(r"^## Планировка[ \t]*$", re.MULTILINE)
    if heading.search(c):
        # Проекты 0.1 могли хранить правила только в CLAUDE.md.
        link = "Для планировки прочитай раздел «Планировка» в CLAUDE.md."
        if not heading.search(a) and link not in a:
            append(agents, link)
    else:
        if not heading.search(a):
            append(agents, (TEMPLATES / "planning.md").read_text(encoding="utf-8"))
        if not re.search(r"^@(?:\./)?AGENTS\.md\s*$", c, re.MULTILINE):
            append(claude, "@AGENTS.md")


def init_project(root, with_skills):
    if root in (SKILL, SKILL.parent, SKILL.parents[1]) or SKILL in root.parents:
        raise SystemExit("Для квартиры выберите отдельную папку вне исходников набора.")
    sources = [(TOOLS, root / "tools")]
    if with_skills:
        manifest = SKILL.parents[1] / "plugin.json"
        if not manifest.is_file() or json.loads(manifest.read_text(encoding="utf-8")).get("name") != "remplanner-skills":
            raise SystemExit("--with-skills требует полной копии репозитория remplanner-skills.")
        for path in sorted(SKILL.parent.glob("*/SKILL.md")):
            sources.append((path.parent, root / ".agents" / "skills" / path.parent.name))

    # До первой записи проверяем пути, включая ссылки на глобально установленные скилы.
    for path in [root / "AGENTS.md", root / "CLAUDE.md", *(dest for _, dest in sources)]:
        if path.resolve() != path:
            raise SystemExit(f"{path} ведёт в другую папку. Проверьте путь установки.")
    tools = root / "tools"
    if tools.exists() and any(p.name != "catalog" for p in tools.iterdir()):
        if not all((tools / name).is_file() for name in ("rp_lib.py", "VERSION")):
            raise SystemExit(f"В {tools} уже есть файлы другого проекта. Проверьте папку установки.")
    if with_skills and not (root / ".agents/skills/setup-remplanner-skills/toolkit/VERSION").is_file():
        for _, dest in sources[1:]:
            if dest.exists() and any(dest.iterdir()):
                raise SystemExit(f"В {dest} уже установлен скил. Уберите --with-skills или выберите другую папку.")
    for source, dest in sources:
        shutil.copytree(source, dest, dirs_exist_ok=True, ignore=IGNORE, copy_function=shutil.copyfile)
    (root / "tools" / "catalog").mkdir(exist_ok=True)
    for folder in ("plan/source", "src", "concepts", "screenshots"):
        path = root / folder
        path.mkdir(parents=True, exist_ok=True)
        if not any(path.iterdir()):
            (path / ".gitkeep").touch()
    for name, template in (
        ("REQUIREMENTS.md", TEMPLATES / "REQUIREMENTS.md"),
        ("rules.json", TOOLS / "reference" / "rules.example.json"),
        (".gitignore", TEMPLATES / "gitignore"),
    ):
        if not (root / name).exists():
            shutil.copyfile(template, root / name)
    instructions(root)
    print(f"remplanner-skills {(TOOLS / 'VERSION').read_text().strip()} — {root}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="папка квартиры")
    parser.add_argument("--with-skills", action="store_true", help="также скопировать набор в .agents/skills/")
    args = parser.parse_args()
    init_project(args.project.resolve(), args.with_skills)
