"""CLI for mcp-tool-catalog."""
from __future__ import annotations
import argparse
import sys
from pathlib import Path
from . import __version__
from .client import introspect, MCPClientError
from .render import to_markdown, to_html


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="mcp-tool-catalog",
        description="Generate human-readable docs for any MCP server's tools.",
    )
    parser.add_argument("command", nargs=argparse.REMAINDER,
                        help="Command to launch the MCP server, e.g. "
                             "mcp-tool-catalog -- mcp-mock-server --config tools.json")
    parser.add_argument("--format", choices=["md", "html"], default="md",
                        help="Output format (default: md).")
    parser.add_argument("-o", "--output",
                        help="Write to a file instead of stdout.")
    parser.add_argument("--timeout", type=float, default=15.0,
                        help="Handshake timeout in seconds (default: 15).")
    parser.add_argument("--version", action="version",
                        version=f"mcp-tool-catalog {__version__}")
    args = parser.parse_args(argv)

    command = args.command
    if command and command[0] == "--":
        command = command[1:]
    if not command:
        print("error: provide a server command after --\n"
              "example: mcp-tool-catalog -- mcp-mock-server", file=sys.stderr)
        return 2

    try:
        surface = introspect(command, timeout=args.timeout)
    except MCPClientError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    except FileNotFoundError:
        print(f"error: could not launch server: {command[0]}", file=sys.stderr)
        return 1

    rendered = to_html(surface) if args.format == "html" else to_markdown(surface)

    if args.output:
        Path(args.output).write_text(rendered, encoding="utf-8")
        n = len(surface.get("tools", []))
        print(f"Wrote {args.output} ({n} tools)")
    else:
        sys.stdout.write(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
