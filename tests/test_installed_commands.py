# SPDX-License-Identifier: Apache-2.0
"""Exercise the actual wheel launchers from an empty directory."""
from importlib import resources
import json
import os
from pathlib import Path
import subprocess
import sys
import sysconfig
import tempfile
import unittest

import koinon_commons

TOOLS = {"json.validate", "json.compare", "sha256.utf8", "rational.calculate",
         "sha256.verify", "manifest.verify_texts"}
PURE = Path(sysconfig.get_path("purelib")).resolve()
INSTALLED = Path(koinon_commons.__file__).resolve().parent == PURE / "koinon_commons"


@unittest.skipUnless(INSTALLED or __name__ == "__main__", "run separately in an installed wheel venv")
class Commands(unittest.TestCase):
    def setUp(self):
        self.assertTrue(INSTALLED, "expected installed package")
        self.assertNotEqual(sys.prefix, sys.base_prefix, "use a venv")
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.cwd = tmp.name

    def send(self, command, *messages):
        exe = Path(sysconfig.get_path("scripts")) / (command + (".exe" if os.name == "nt" else ""))
        self.assertTrue(exe.is_file(), f"missing launcher {exe}")
        env = dict(os.environ, PYTHONNOUSERSITE="1")
        env.pop("PYTHONPATH", None)
        raw = "".join(json.dumps(msg) + "\n" for msg in messages).encode()
        proc = subprocess.run([str(exe)], input=raw, cwd=self.cwd, env=env, capture_output=True, timeout=10)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stderr, b"")
        return [json.loads(line) for line in proc.stdout.splitlines()]

    def test_assets_and_cli(self):
        manifest = json.loads(resources.files("koinon_commons").joinpath("manifest.json").read_bytes())
        self.assertEqual({row["id"] for row in manifest["tools"]}, TOOLS)
        server = Path(sysconfig.get_path("data")) / "share/koinon-agent-commons/server.json"
        self.assertEqual(json.loads(server.read_bytes())["version"], manifest["version"])
        replies = self.send("koinon", {"tool": "json.compare", "input": {"left": 1, "right": True}})
        self.assertEqual(replies, [{"ok": True, "result": {"equal": False}}])

    def check_list(self, reply):
        self.assertEqual(reply["id"], 2)
        tools = reply["result"]["tools"]
        self.assertEqual(len(tools), len(TOOLS))
        self.assertEqual({tool["name"] for tool in tools}, TOOLS)

    def test_legacy(self):
        init = {"protocolVersion": "2025-11-25", "capabilities": {}, "clientInfo": {"name": "test", "version": "1"}}
        start, listing = self.send("koinon-mcp",
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": init},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
        self.assertEqual(start["result"]["protocolVersion"], init["protocolVersion"])
        self.check_list(listing)

    def test_modern_launchers(self):
        meta = {"io.modelcontextprotocol/protocolVersion": "2026-07-28",
                "io.modelcontextprotocol/clientCapabilities": {},
                "io.modelcontextprotocol/clientInfo": {"name": "test", "version": "1"}}
        for cmd in ("koinon-mcp-modern", "koinon-agent-commons"):
            with self.subTest(command=cmd):
                reply, = self.send(cmd, {"jsonrpc": "2.0", "id": 2, "method": "tools/list",
                                         "params": {"_meta": meta}})
                self.check_list(reply)


if __name__ == "__main__":
    unittest.main()
