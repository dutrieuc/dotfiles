#!/bin/python3
"""Resolve a version-only conflict in a module __manifest__.py during rebase.

Re-applies the replayed commit's bump on top of the rebased (HEAD) version,
following the repo convention: [IMP]/[ADD] -> minor, [FIX]/[PERF]/... 
"""
import ast, os, re, shutil, subprocess, sys

def sh(*a):
    return subprocess.run(a, capture_output=True, text=True, check=True).stdout

conflicted = [p for p in sh("git", "diff", "--name-only", "--diff-filter=U").split("\n") if p]
manifests = [p for p in conflicted if p.endswith("__manifest__.py")]
others = [p for p in conflicted if not p.endswith("__manifest__.py")]
if others:
    sys.exit("non-manifest conflicts, resolve by hand: " + ", ".join(others))
if not manifests:
    sys.exit("no conflicted manifest")

msg = open(".git/rebase-merge/message").read()
tag = re.match(r"\s*\[(\w+)\]", msg)
tag = tag.group(1) if tag else "FIX"
kind = "minor" if tag in ("IMP", "ADD", "REF") else "patch"

for path in manifests:
    module = path.split("/")[0]
    s = open(path).read()
    m = re.search(r'<<<<<<< HEAD\n(?P<ours>.*?)\|\|\|\|\|\|\| [^\n]*\n'
                  r'(?P<base>.*?)=======\n(?P<theirs>.*?)>>>>>>> [^\n]*\n', s, flags=re.S)
    if not m:
        sys.exit(f"{path}: no diff3 conflict hunk found")
    for side in ("ours", "base", "theirs"):
        lines = [l for l in m[side].splitlines() if l.strip()]
        if len(lines) != 1 or '"version"' not in lines[0]:
            sys.exit(f"{path}: hunk is not version-only, resolve by hand:\n{m.group(0)}")

    def parse(side):
        return [int(x) for x in re.search(r'"version"\s*:\s*"([\d.]+)"', m[side]).group(1).split(".")]

    ours, base, theirs = parse("ours"), parse("base"), parse("theirs")
    # Odoo manifests use either "<major>.<minor>.<patch>" or the serie-prefixed
    # "19.0.<major>.<minor>.<patch>": the module's own triplet is the last 3 parts.
    if not (len(ours) == len(base) == len(theirs)) or len(ours) < 3:
        sys.exit(f"{path}: unexpected version shapes {ours} {base} {theirs}")
    if theirs <= base:
        sys.exit(f"{path}: commit did not bump the version ({base} -> {theirs})")
    major, minor, patch = len(ours) - 3, len(ours) - 2, len(ours) - 1
    new = list(ours)
    bumped = major if theirs[major] > base[major] else (minor if kind == "minor" else patch)
    new[bumped] += 1
    for i in range(bumped + 1, len(new)):
        new[i] = 0

    # migration scripts shipped by this commit must sit under the new version.
    # They move one by one rather than as a folder: the destination version may
    # already hold scripts from an earlier commit, or a stray __pycache__ dir.
    added = [p for p in sh("git", "diff", "--name-only", "--cached", "--diff-filter=A").split("\n")
             if p.startswith(f"{module}/migrations/")]
    folders = {p.split("/")[2] for p in added}
    if len(folders) > 1:
        sys.exit(f"{path}: commit ships several migration folders {folders}, resolve by hand")
    new_ver = ".".join(str(x) for x in new)
    moved = []
    for src in added:
        folder, rest = src.split("/")[2], "/".join(src.split("/")[3:])
        dst = f"{module}/migrations/{new_ver}/{rest}"
        if folder == new_ver:
            continue
        if os.path.exists(dst):
            sys.exit(f"{dst} already exists, resolve by hand")
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        sh("git", "mv", src, dst)
        moved.append((src, dst))
        print(f"  migrations: {src} -> {dst}")
    # clean up the source folders the moves emptied
    for folder in {src.split("/")[2] for src, _dst in moved}:
        old_dir = f"{module}/migrations/{folder}"
        shutil.rmtree(f"{old_dir}/__pycache__", ignore_errors=True)
        if os.path.isdir(old_dir) and not os.listdir(old_dir):
            os.rmdir(old_dir)
        elif os.path.isdir(old_dir):
            print(f"  note: {old_dir} still holds {', '.join(sorted(os.listdir(old_dir)))}")

    s = s[:m.start()] + f'    "version": "{new_ver}",\n' + s[m.end():]
    if "<<<<<<<" in s or ">>>>>>>" in s:
        sys.exit(f"{path}: other conflicts remain, resolve by hand")
    open(path, "w").write(s)
    ast.literal_eval(open(path).read())
    sh("git", "add", path)
    print(f"{path}: [{tag}] {'.'.join(map(str, base))} -> {'.'.join(map(str, theirs))}"
          f" replayed as {'.'.join(map(str, ours))} -> {new_ver}")
