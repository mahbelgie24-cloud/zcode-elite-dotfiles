#!/usr/bin/env python3
"""Apply ZCode Elite templates into a target ~/.zcode directory.

Works on Windows, Linux and macOS: the Windows-style MCP launch command in the
template (`cmd /c npx ...`) is rewritten to plain `npx` on POSIX systems, and
all paths are resolved for the current platform.

Merges (never replaces) existing config files so the recipient keeps their
own account/login/projects state.

Usage:
  python apply.py --target /home/user/.zcode --templates templates --python python3
  python apply.py --target C:\\Users\\<user>\\.zcode --templates templates --python python
"""
import argparse
import json
import os
import shutil
import sys

IS_WINDOWS = os.name == "nt"


def load_json(path, default):
    try:
        with open(path, encoding="utf-8-sig") as fh:
            return json.load(fh)
    except FileNotFoundError:
        return default
    except Exception as exc:  # corrupted existing file: keep a copy, start fresh
        backup = path + ".broken"
        try:
            shutil.copyfile(path, backup)
            print(f"[warn] {path} is not valid JSON ({exc}); backed up to {backup}")
        except Exception:
            pass
        return default


def save_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    os.replace(tmp, path)


def deep_merge(base, override):
    """Return base merged with override: dicts merge recursively, other values win."""
    if isinstance(base, dict) and isinstance(override, dict):
        out = dict(base)
        for key, value in override.items():
            out[key] = deep_merge(out.get(key), value) if key in out else value
        return out
    return override


def substitute(node, values):
    if isinstance(node, dict):
        return {k: substitute(v, values) for k, v in node.items()}
    if isinstance(node, list):
        return [substitute(v, values) for v in node]
    if isinstance(node, str):
        for key, value in values.items():
            node = node.replace("{{" + key + "}}", value)
        return node
    return node


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", required=True, help="target .zcode directory")
    parser.add_argument("--python", default="python", help="python executable name")
    parser.add_argument("--python-prefix", default="",
                        help="extra interpreter args before the script path, e.g. -3")
    parser.add_argument("--templates", required=True, help="templates directory")
    args = parser.parse_args()

    target = os.path.abspath(args.target)
    templates = os.path.abspath(args.templates)

    # 1) cli/config.json — MCP + hooks + plugins
    cli_path = os.path.join(target, "cli", "config.json")
    cli_template = load_json(os.path.join(templates, "cli.config.template.json"), {})
    cli_values = {
        "TARGET": target,
        "PYTHON": args.python,
        "MEMORY_FILE": os.path.join(target, "memory", "memory.json"),
        "HOOK_PRETOOLUSE": os.path.join(target, "hooks", "block-dangerous.py"),
        "HOOK_POSTTOOLUSE": os.path.join(target, "hooks", "format-on-edit.py"),
    }
    cli_override = substitute(cli_template, cli_values)

    if not IS_WINDOWS:
        # Template uses `cmd /c npx -y <pkg>`; POSIX runs npx directly.
        for server in cli_override.get("mcp", {}).get("servers", {}).values():
            cmd, cmd_args = server.get("command"), server.get("args", [])
            if cmd == "cmd" and cmd_args[:2] == ["/c", "npx"]:
                server["command"] = "npx"
                server["args"] = cmd_args[2:]

    prefix = [p for p in args.python_prefix.split() if p]
    for event_groups in cli_override.get("hooks", {}).get("events", {}).values():
        for group in event_groups:
            for hook in group.get("hooks", []):
                if hook.get("type") == "process":
                    hook["args"] = prefix + list(hook.get("args", []))

    existing_cli = load_json(cli_path, {})
    save_json(cli_path, deep_merge(existing_cli, cli_override))
    print(f"[ok] merged {cli_path}")

    # 2) v2/setting.json — portable behavior/preference keys only
    setting_path = os.path.join(target, "v2", "setting.json")
    setting_template = load_json(os.path.join(templates, "setting.template.json"), {})
    existing_setting = load_json(setting_path, {})
    save_json(setting_path, deep_merge(existing_setting, setting_template))
    print(f"[ok] merged {setting_path}")

    # 3) memory dir for the memory MCP server (starts empty on the target)
    os.makedirs(os.path.join(target, "memory"), exist_ok=True)
    print("[ok] ensured memory/ directory")


if __name__ == "__main__":
    sys.exit(main())
