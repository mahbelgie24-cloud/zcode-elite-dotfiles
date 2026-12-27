"""Tests for scripts/apply.py merge semantics."""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = os.path.join(ROOT, "scripts", "apply.py")
TEMPLATES = os.path.join(ROOT, "templates")


def load_apply_module():
    spec = importlib.util.spec_from_file_location("apply_mod", APPLY)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_apply(target, python="python3", npx=""):
    cmd = [sys.executable, "-I", APPLY, "--target", target,
           "--templates", TEMPLATES, "--python", python]
    if npx:
        cmd += ["--npx", npx]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    if proc.returncode != 0:
        raise AssertionError(proc.stderr + proc.stdout)
    return proc


class ApplyMergeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.target = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rel, data):
        path = os.path.join(self.target, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(data, fh)
        return path

    def read(self, rel):
        with open(os.path.join(self.target, rel), encoding="utf-8") as fh:
            return json.load(fh)

    def test_preserves_existing_hooks_and_dedupes(self):
        self.write("cli/config.json", {
            "hooks": {"events": {"PreToolUse": [
                {"matcher": "Bash", "hooks": [
                    {"type": "process", "command": "my-guard", "args": ["x.py"]}
                ]}
            ]}},
            "mcp": {"servers": {"old": {"command": "old"}}},
            "keepMe": True,
        })
        run_apply(self.target)
        cfg = self.read("cli/config.json")
        pre = cfg["hooks"]["events"]["PreToolUse"]
        self.assertEqual(len(pre), 1)
        commands = [h["command"] for h in pre[0]["hooks"]]
        self.assertIn("my-guard", commands)
        self.assertIn("python3", commands)
        self.assertTrue(cfg["keepMe"])
        self.assertIn("old", cfg["mcp"]["servers"])

        # Re-running is idempotent: no duplicate hooks.
        run_apply(self.target)
        cfg2 = self.read("cli/config.json")
        pre2 = cfg2["hooks"]["events"]["PreToolUse"]
        self.assertEqual(len(pre2[0]["hooks"]), len(pre[0]["hooks"]))

    def test_settings_fill_missing_only(self):
        self.write("v2/setting.json", {"memoryEnabled": True, "toolSearchMode": "off", "account": "keep"})
        run_apply(self.target)
        settings = self.read("v2/setting.json")
        self.assertIs(settings["memoryEnabled"], True)
        self.assertEqual(settings["toolSearchMode"], "off")
        self.assertEqual(settings["account"], "keep")
        self.assertIn("zcodeInteractionBehavior", settings)

    def test_posix_mcp_uses_npx(self):
        run_apply(self.target, python="/usr/bin/python3", npx="/usr/local/bin/npx")
        cfg = self.read("cli/config.json")
        ctx = cfg["mcp"]["servers"]["context7"]
        self.assertEqual(ctx["command"], "/usr/local/bin/npx")
        self.assertEqual(ctx["args"][0], "-y")
        self.assertTrue(ctx["args"][1].startswith("@upstash/context7-mcp@"))

    def test_memory_path_and_hooks_are_absolute(self):
        run_apply(self.target)
        cfg = self.read("cli/config.json")
        self.assertTrue(cfg["mcp"]["servers"]["memory"]["env"]["MEMORY_FILE_PATH"]
                        .startswith(self.target))
        hook = cfg["hooks"]["events"]["PreToolUse"][0]["hooks"][0]
        self.assertEqual(hook["command"], "python3")
        self.assertTrue(os.path.isabs(hook["args"][-1]))

    def test_corrupt_json_is_backed_up(self):
        path = os.path.join(self.target, "cli", "config.json")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("{broken")
        run_apply(self.target)
        self.assertTrue(os.path.exists(path + ".broken"))
        self.assertIn("hooks", self.read("cli/config.json"))

    def test_load_json_reraises_oserror(self):
        module = load_apply_module()
        with self.assertRaises(OSError):
            module.load_json(self.target, {})  # directory -> IsADirectoryError


class ApplyPlatformTest(unittest.TestCase):
    def test_windows_rewrite_keeps_cmd_when_no_npx_path(self):
        module = load_apply_module()
        module.IS_WINDOWS = True
        cli = {"mcp": {"servers": {"a": {"command": "cmd", "args": ["/c", "npx", "-y", "pkg@1"]}}}}
        module.rewrite_mcp_commands(cli, "")
        self.assertEqual(cli["mcp"]["servers"]["a"]["command"], "cmd")

    def test_windows_rewrite_uses_absolute_npx(self):
        module = load_apply_module()
        module.IS_WINDOWS = True
        cli = {"mcp": {"servers": {"a": {"command": "cmd", "args": ["/c", "npx", "-y", "pkg@1"]}}}}
        module.rewrite_mcp_commands(cli, r"C:\node\npx.cmd")
        server = cli["mcp"]["servers"]["a"]
        self.assertEqual(server["command"], r"C:\node\npx.cmd")
        self.assertEqual(server["args"], ["-y", "pkg@1"])


if __name__ == "__main__":
    unittest.main()
