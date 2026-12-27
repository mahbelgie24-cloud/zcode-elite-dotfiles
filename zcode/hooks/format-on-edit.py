#!/usr/bin/env python3
"""PostToolUse(Edit|Write) formatter — formats the edited file without
fighting the repo's style.

Rules:
  .go  -> gofmt (canonical; runs whenever gofmt exists)
  .rs  -> rustfmt (canonical; runs whenever rustfmt exists)
  .sh  -> shfmt (canonical; runs whenever shfmt exists)
  .py  -> ruff/black only if ruff.toml / pyproject [tool.ruff|tool.black]
  js/ts/css/html/json -> prettier only if a prettier config or a prettier
      dependency exists in the project

Never raises: any error is swallowed (exit 0 always). Note: prettier may load
a repo-local prettier.config.js, i.e. it executes project code on edit — only
projects that already opted in via a prettier config are affected.
"""
import sys
import json
import os
import shutil
import subprocess

JS_EXTS = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs",
           ".json", ".css", ".scss", ".html"}
PRETTIER_CFGS = (".prettierrc", ".prettierrc.json", ".prettierrc.yml",
                 ".prettierrc.yaml", ".prettierrc.js", ".prettierrc.cjs",
                 ".prettierrc.mjs", ".prettierrc.toml",
                 "prettier.config.js", "prettier.config.cjs",
                 "prettier.config.mjs", "prettier.config.ts")


def read_file(path):
    try:
        with open(path, encoding="utf-8", errors="ignore") as fh:
            return fh.read()
    except Exception:
        return ""


def find_project(path):
    cur = os.path.dirname(os.path.abspath(path))
    for _ in range(8):
        for marker in (".git", "package.json", "pyproject.toml", "go.mod", "Cargo.toml"):
            if os.path.exists(os.path.join(cur, marker)):
                return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            return cur
        cur = parent
    return cur


def run(cmd, cwd):
    try:
        subprocess.run(cmd, capture_output=True, timeout=15, cwd=cwd)
    except Exception:
        pass


def read_payload():
    """Decode stdin robustly: PowerShell may send UTF-8 with BOM or UTF-16."""
    raw = sys.stdin.buffer.read()
    if raw.startswith(b"\xff\xfe") or raw.startswith(b"\xfe\xff"):
        text = raw.decode("utf-16", errors="replace")
    else:
        if raw.startswith(b"\xef\xbb\xbf"):
            raw = raw[3:]
        if len(raw) >= 2 and raw[1:2] == b"\x00":
            try:
                text = raw.decode("utf-16-le")
            except UnicodeDecodeError:
                text = raw.decode("utf-8", errors="replace")
        else:
            text = raw.decode("utf-8", errors="replace")
    return json.loads(text.strip())


def main():
    try:
        data = read_payload()
    except Exception:
        return
    if not isinstance(data, dict):
        return
    tool_input = data.get("tool_input") or data.get("input") or {}
    if not isinstance(tool_input, dict):
        return
    path = str(tool_input.get("file_path") or tool_input.get("path") or "")
    if not path or not os.path.isfile(path):
        return

    ext = os.path.splitext(path)[1].lower()
    project = find_project(path)

    def project_has(*names):
        return any(os.path.exists(os.path.join(project, n)) for n in names)

    if ext == ".go" and shutil.which("gofmt"):
        run(["gofmt", "-w", path], project)
        return
    if ext == ".rs" and shutil.which("rustfmt"):
        run(["rustfmt", path], project)
        return
    if ext == ".py":
        conf = read_file(os.path.join(project, ".ruff.toml")) or \
            read_file(os.path.join(project, "ruff.toml")) or \
            read_file(os.path.join(project, "pyproject.toml"))
        if shutil.which("ruff") and ("[tool.ruff" in conf or
                                     project_has(".ruff.toml", "ruff.toml")):
            run(["ruff", "format", "--quiet", path], project)
        elif shutil.which("black") and "[tool.black]" in conf:
            run(["black", "--quiet", path], project)
        return
    if ext in JS_EXTS:
        pkg = read_file(os.path.join(project, "package.json"))
        has_cfg = project_has(*PRETTIER_CFGS) or '"prettier"' in pkg
        if has_cfg and shutil.which("prettier"):
            run(["prettier", "--write", "--log-level", "silent", path], project)
        return
    if ext == ".sh" and shutil.which("shfmt"):
        run(["shfmt", "-w", path], project)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
