#!/usr/bin/env python3
"""Classify the repo's Odoo modules by dependency depth and print a markdown report.

Level 0 = modules that depend on no other module of this repo.
Level N = modules whose deepest local dependency is at level N-1.
Dependencies on modules outside this repo (standard Odoo addons) are ignored.
"""

import ast
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent


def find_modules(root):
    modules = {}
    for path in sorted(root.iterdir()):
        manifest = path / "__manifest__.py"
        if path.is_dir() and manifest.exists():
            try:
                data = ast.literal_eval(manifest.read_text())
            except (ValueError, SyntaxError) as exc:
                print(f"<!-- skipped {path.name}: unparsable manifest ({exc}) -->")
                continue
            modules[path.name] = data.get("depends", [])
    return modules


def compute_levels(modules):
    levels = {}
    visiting = set()

    def level(name):
        if name in levels:
            return levels[name]
        if name in visiting:
            raise ValueError(f"dependency cycle involving {name!r}")
        visiting.add(name)
        local_deps = [d for d in modules[name] if d in modules]
        levels[name] = 1 + max((level(d) for d in local_deps), default=-1)
        visiting.discard(name)
        return levels[name]

    for name in modules:
        level(name)
    return levels


def main():
    modules = find_modules(ROOT)
    levels = compute_levels(modules)

    print(f"# Module topological classification ({ROOT.name})\n")
    print(f"{len(modules)} modules. Level 0 depends on no local module; "
          "level N depends on at least one level N-1 module.\n")
    for lvl in range(max(levels.values()) + 1):
        names = sorted(n for n, l in levels.items() if l == lvl)
        print(f"## Level {lvl}\n")
        for name in names:
            local = sorted(d for d in modules[name] if d in modules)
            deps = f" — depends on: {', '.join(local)}" if local else ""
            print(f"- `{name}`{deps}")
        print()


if __name__ == "__main__":
    main()
