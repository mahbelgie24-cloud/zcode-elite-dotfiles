#!/usr/bin/env python3
"""Apply ZCode Elite templates into a target ~/.zcode directory.

Works on Windows, Linux and macOS:
- MCP launch commands are rewritten for the current platform (`cmd /c npx ...`
  on Windows, plain `npx` on POSIX) and use absolute interpreter paths when
  the installer passes `--npx`.
- Hook registrations are merged without deleting hooks the recipient already
  had (deduplicated by command + args).
- Settings are merged with "fill missing keys only" so existing choices of the
  recipient are never overwritten.
- All paths are resolved for the current platform.

Usage:
  python apply.py --target /home/user/.zcode --templates templates --python /usr/bin/python3
  python apply.py --target C:\\Users\\<user>\\.zcode --templates templates --python C:\\...\\python.exe
"""
import argparse
import copy
import json
import os
import shutil
import sys

IS_WINDOWS = os.name == "nt"


def load_json(path, default):
    """Load JSON; return default only when the file is missing or unparseable.

    OSError (permissions, I/O) is re-raised: silently returning an empty dict
    would make save_json overwrite a config we failed to read.
    """
    try:
        with open(path, encoding="utf-8-sig") as fh:
            return json.load(fh)
    except FileNotFoundError:
        return default
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        backup = path + ".broken"
        try:
            shutil.copyfile(path, backup)
            print(f"[warn] {path} is not valid JSON ({exc}); backed up to {backup}")
        except OSError:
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


def _hook_key(hook):
    return json.dumps([hook.get("command"), hook.get("args", [])], sort_keys=True)


def merge_hook_events(existing, incoming):
    """Merge hooks.events lists: keep existing hooks, append only missing ones."""
    result = copy.deepcopy(existing) if isinstance(existing, dict) else {}
    for event, groups in (incoming or {}).items():
        current = result.get(event)
        current = copy.deepcopy(current) if isinstance(current, list) else []
        for group in groups:
            matcher = group.get("matcher")
            target = next((g for g in current if g.get("matcher") == matcher), None)
            if target is None:
                current.append(copy.deepcopy(group))
                continue
            existing_hooks = target.setdefault("hooks", [])
            seen = {_hook_key(h) for h in existing_hooks}
            for hook in group.get("hooks", []):
                key = _hook_key(hook)
                if key not in seen:
                    existing_hooks.append(copy.deepcopy(hook))
                    seen.add(key)
        result[event] = current
    return result


def merge_cli(existing, override):
    merged = deep_merge(existing, override)
    existing_events = ((existing or {}).get("hooks") or {}).get("events")
    incoming_events = ((override or {}).get("hooks") or {}).get("events")
    if isinstance(incoming_events, dict):
        hooks = merged.setdefault("hooks", {})
        hooks["events"] = merge_hook_events(existing_events, incoming_events)
    return merged


def merge_settings(existing, template):
    """Fill only missing keys so the recipient's own choices are preserved."""
    out = dict(existing) if isinstance(existing, dict) else {}
    for key, value in template.items():
        if key not in out:
            out[key] = value
    return out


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


def rewrite_mcp_commands(cli, npx_path):
    """Normalize `cmd /c npx -y <pkg>` entries for the current platform."""
    for server in cli.get("mcp", {}).get("servers", {}).values():
        cmd, cmd_args = server.get("command"), server.get("args", [])
        if cmd == "cmd" and cmd_args[:2] == ["/c", "npx"]:
            pkg_args = cmd_args[2:]
            if IS_WINDOWS and not npx_path:
                continue  # keep the `cmd /c npx` fallback
            server["command"] = npx_path or "npx"
            server["args"] = pkg_args


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", required=True, help="target .zcode directory")
    parser.add_argument("--python", default="python", help="python executable (absolute if possible)")
    parser.add_argument("--python-prefix", default="",
                        help="extra interpreter args before the script path, e.g. -3")
    parser.add_argument("--npx", default="", help="absolute npx executable (optional)")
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
    rewrite_mcp_commands(cli_override, args.npx.strip())

    prefix = [p for p in args.python_prefix.split() if p]
    for event_groups in cli_override.get("hooks", {}).get("events", {}).values():
        for group in event_groups:
            for hook in group.get("hooks", []):
                if hook.get("type") == "process":
                    hook["args"] = prefix + list(hook.get("args", []))

    existing_cli = load_json(cli_path, {})
    if not isinstance(existing_cli, dict):
        existing_cli = {}
    save_json(cli_path, merge_cli(existing_cli, cli_override))
    print(f"[ok] merged {cli_path}")

    # 2) v2/setting.json — portable behavior/preference keys (fill missing only)
    setting_path = os.path.join(target, "v2", "setting.json")
    setting_template = load_json(os.path.join(templates, "setting.template.json"), {})
    existing_setting = load_json(setting_path, {})
    if not isinstance(existing_setting, dict):
        existing_setting = {}
    save_json(setting_path, merge_settings(existing_setting, setting_template))
    print(f"[ok] merged {setting_path}")

    # 3) memory dir for the memory MCP server (starts empty on the target)
    os.makedirs(os.path.join(target, "memory"), exist_ok=True)
    print("[ok] ensured memory/ directory")


if __name__ == "__main__":
    sys.exit(main())
