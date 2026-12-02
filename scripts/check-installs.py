#!/usr/bin/env python3
"""Install one or all workflow kits into disposable projects and check their locks."""
import argparse
import json
import shlex
import subprocess
import tempfile
from pathlib import Path

from build import ROOT, install, validate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kit", nargs="?", help="workflow ID (default: all)")
    args = parser.parse_args()
    data = json.loads((ROOT / "data/catalog.json").read_text(encoding="utf-8"))
    skills, _ = validate(data)
    kits = [k for k in data["kits"] if not args.kit or k["id"] == args.kit]
    if not kits:
        parser.error("Unknown workflow: " + args.kit)
    for kit in kits:
        items = [skills[key] for key in kit["skills"]]
        with tempfile.TemporaryDirectory(prefix="field-guide-") as folder:
            project = Path(folder)
            subprocess.run(["git", "init", "-q"], cwd=project, check=True)
            for command in install(data, items).splitlines():
                subprocess.run(shlex.split(command), cwd=project, check=True)
            lock = json.loads((project / "skills-lock.json").read_text(encoding="utf-8"))["skills"]
            names = {p.parent.name for p in project.glob(".claude/skills/*/SKILL.md")}
            if names != set(kit["skills"]) or set(lock) != names:
                raise SystemExit(f"{kit['id']} has unexpected skills: {sorted(names)}")
            for item in items:
                entry = lock[item["id"]]
                pin = data["sources"][item["repo"]]["commit"]
                if (entry["commit"], entry["skillPath"]) != (pin, item["path"]):
                    raise SystemExit(f"Source mismatch: {item['id']}")
        print(f"Install verified: {kit['id']}", flush=True)


if __name__ == "__main__":
    main()
