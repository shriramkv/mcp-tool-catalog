"""A tiny stdio MCP client: spawn a server, handshake, list tools.

Standard library only. Just enough of the protocol to introspect a server.
"""
from __future__ import annotations
import json
import subprocess
from . import PROTOCOL_VERSION, __version__


class MCPClientError(RuntimeError):
    pass


class StdioMCPClient:
    def __init__(self, command: list[str], timeout: float = 15.0):
        self.command = command
        self.timeout = timeout
        self._proc: subprocess.Popen | None = None
        self._id = 0

    def __enter__(self):
        self._proc = subprocess.Popen(
            self.command,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, bufsize=1,
        )
        return self

    def __exit__(self, *exc):
        if self._proc:
            try:
                self._proc.stdin.close()
            except Exception:
                pass
            try:
                self._proc.wait(timeout=3)
            except Exception:
                self._proc.kill()

    def _send(self, method: str, params: dict | None = None, notify: bool = False):
        assert self._proc and self._proc.stdin
        msg = {"jsonrpc": "2.0", "method": method}
        if not notify:
            self._id += 1
            msg["id"] = self._id
        if params is not None:
            msg["params"] = params
        self._proc.stdin.write(json.dumps(msg) + "\n")
        self._proc.stdin.flush()
        if notify:
            return None
        return self._read_reply(self._id)

    def _read_reply(self, expect_id: int):
        assert self._proc and self._proc.stdout
        while True:
            line = self._proc.stdout.readline()
            if not line:
                raise MCPClientError("server closed the stream before replying")
            line = line.strip()
            if not line:
                continue
            data = json.loads(line)
            if data.get("id") == expect_id:
                if "error" in data:
                    raise MCPClientError(str(data["error"]))
                return data.get("result", {})

    def initialize(self) -> dict:
        result = self._send("initialize", {
            "protocolVersion": PROTOCOL_VERSION,
            "capabilities": {},
            "clientInfo": {"name": "mcp-tool-catalog", "version": __version__},
        })
        self._send("notifications/initialized", {}, notify=True)
        return result

    def list_tools(self) -> list[dict]:
        result = self._send("tools/list", {})
        return result.get("tools", [])


def introspect(command: list[str], timeout: float = 15.0) -> dict:
    """Return {'server': {...}, 'tools': [...]} for a server command."""
    with StdioMCPClient(command, timeout=timeout) as client:
        info = client.initialize()
        tools = client.list_tools()
    return {
        "server": info.get("serverInfo", {}),
        "protocolVersion": info.get("protocolVersion"),
        "tools": tools,
    }
