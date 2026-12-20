#!/usr/bin/env python3
"""Read-only MCP server for intent-memory.

Exposes the retrieval half of the skill over the Model Context Protocol so any
MCP-capable client can ask "what have we already decided about this?" before it
starts work. Writes stay on the CLI, behind explicit authorization.

Usage:
    claude mcp add intent-memory -- python -X utf8 <path>/scripts/mcp_server.py
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

SERVER_NAME = "intent-memory"
SERVER_VERSION = "0.6.12"
PROTOCOL_VERSION = "2025-06-18"

TOOLS = [
    {
        "name": "memory_brief",
        "description": (
            "Return the judgments, conditions and exceptions that already apply "
            "to a task, within a character budget. Call this once before starting "
            "substantive work on a project that may have prior decisions."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Object, action and goal, e.g. '审批 列表 状态'.",
                },
                "project": {
                    "type": "string",
                    "description": "Registered project id. Omit to use workspace mapping or global only.",
                },
                "limit": {"type": "integer", "minimum": 1, "maximum": 20, "default": 5},
                "budget": {
                    "type": "integer",
                    "default": 6000,
                    "description": "Compact JSON character budget, not tokens.",
                },
            },
            "required": ["query"],
        },
    },
    {
        "name": "memory_show",
        "description": (
            "Expand one or more judgments by id: full reason, original quote, "
            "scope, exceptions, and supersede history."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "id": {
                    "oneOf": [
                        {"type": "string"},
                        {"type": "array", "items": {"type": "string"}},
                    ],
                    "description": "Event id, or a list of event ids.",
                },
                "project": {"type": "string"},
            },
            "required": ["id"],
        },
    },
    {
        "name": "memory_check",
        "description": "Verify store consistency: schema, inbox, index freshness.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]


def _default_root() -> Path:
    """和 intent.py 保持一致：环境变量 > 仓库根 > 用户目录。"""
    env = os.environ.get("INTENT_HOME")
    if env:
        return Path(env).expanduser()
    repo = Path(__file__).resolve().parents[1]
    if (repo / "version.json").exists() and (repo / "SKILL.md").exists():
        return repo
    return Path.home() / ".intent-memory"


def run_cli(root: Path, argv: list[str]) -> dict:
    """Call the skill CLI and return its parsed JSON result."""
    script = root / "scripts" / "intent.py"
    if script.exists():
        cmd = [sys.executable, "-X", "utf8", str(script), "--root", str(root)]
    else:
        # pip 安装：没有仓库目录，用模块入口，root 由环境变量指过去
        cmd = [sys.executable, "-X", "utf8", "-m", "intent_memory.intent", "--root", str(root)]
    cmd.extend(argv)
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    out = (proc.stdout or "").strip()
    if not out:
        raise RuntimeError((proc.stderr or "empty CLI output").strip())
    return json.loads(out)


def handle_call(root: Path, name: str, args: dict) -> str:
    if name == "memory_brief":
        argv = ["brief", "--query", str(args.get("query", ""))]
        if args.get("project"):
            argv += ["--project", str(args["project"])]
        if args.get("limit"):
            argv += ["--limit", str(int(args["limit"]))]
        if args.get("budget"):
            argv += ["--budget", str(int(args["budget"]))]
        return json.dumps(run_cli(root, argv), ensure_ascii=False)

    if name == "memory_show":
        ids = args.get("id")
        ids = [ids] if isinstance(ids, str) else list(ids or [])
        if not ids:
            raise ValueError("memory_show needs at least one id")
        argv = ["show"]
        for event_id in ids:
            argv += ["--id", str(event_id)]
        if args.get("project"):
            argv += ["--project", str(args["project"])]
        return json.dumps(run_cli(root, argv), ensure_ascii=False)

    if name == "memory_check":
        return json.dumps(run_cli(root, ["check"]), ensure_ascii=False)

    raise KeyError(name)


def reply(message_id, result=None, error=None) -> dict:
    body = {"jsonrpc": "2.0", "id": message_id}
    if error is not None:
        body["error"] = error
    else:
        body["result"] = result
    return body


def serve(root: Path) -> int:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
        except json.JSONDecodeError:
            error = {"code": -32700, "message": "parse error"}
            print(json.dumps(reply(None, error=error)), flush=True)
            continue

        method = request.get("method")
        message_id = request.get("id")

        if method == "initialize":
            result = {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            }
        elif method in {"notifications/initialized", "notifications/cancelled"}:
            continue
        elif method == "ping":
            result = {}
        elif method == "tools/list":
            result = {"tools": TOOLS}
        elif method == "tools/call":
            params = request.get("params") or {}
            name = params.get("name")
            try:
                text = handle_call(root, name, params.get("arguments") or {})
                result = {"content": [{"type": "text", "text": text}], "isError": False}
            except Exception as exc:  # surface store errors to the client, not the log
                result = {
                    "content": [{"type": "text", "text": f"{type(exc).__name__}: {exc}"}],
                    "isError": True,
                }
        else:
            error = {"code": -32601, "message": f"unknown method: {method}"}
            print(json.dumps(reply(message_id, error=error)), flush=True)
            continue

        if message_id is not None:
            print(json.dumps(reply(message_id, result=result), ensure_ascii=False), flush=True)

    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root", type=Path, default=_default_root(),
        help="Skill directory holding data/. Defaults to the parent of scripts/.",
    )
    args = parser.parse_args()
    return serve(args.root.resolve())


if __name__ == "__main__":
    raise SystemExit(main())
