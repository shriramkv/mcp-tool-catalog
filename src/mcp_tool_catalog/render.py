"""Render an introspected server surface as Markdown or HTML."""
from __future__ import annotations
import html
from typing import Any


def _params_table(schema: dict) -> list[str]:
    props = (schema or {}).get("properties", {})
    required = set((schema or {}).get("required", []))
    if not props:
        return ["_No parameters._", ""]
    lines = ["| Parameter | Type | Required | Description |",
             "|-----------|------|----------|-------------|"]
    for name, spec in props.items():
        typ = spec.get("type", "any")
        req = "yes" if name in required else "no"
        desc = spec.get("description", "").replace("\n", " ")
        lines.append(f"| `{name}` | {typ} | {req} | {desc} |")
    lines.append("")
    return lines


def to_markdown(surface: dict[str, Any]) -> str:
    server = surface.get("server", {})
    tools = surface.get("tools", [])
    name = server.get("name", "MCP server")
    version = server.get("version", "")
    out = [f"# {name} — tool catalog", ""]
    if version:
        out.append(f"**Server version:** {version}  ")
    if surface.get("protocolVersion"):
        out.append(f"**Protocol:** {surface['protocolVersion']}  ")
    out.append(f"**Tools:** {len(tools)}")
    out.append("")
    if tools:
        out.append("## Contents")
        for t in tools:
            anchor = t["name"].lower().replace("_", "-")
            out.append(f"- [`{t['name']}`](#{anchor})")
        out.append("")
    for t in tools:
        out.append(f"## `{t['name']}`")
        out.append("")
        if t.get("description"):
            out.append(t["description"])
            out.append("")
        out.extend(_params_table(t.get("inputSchema", {})))
    return "\n".join(out).rstrip() + "\n"


def to_html(surface: dict[str, Any]) -> str:
    md = to_markdown(surface)
    # deliberately simple: wrap the markdown in a <pre> with light styling,
    # so the tool stays zero-dependency and does not need a markdown engine.
    body = html.escape(md)
    server = surface.get("server", {})
    title = html.escape(server.get("name", "MCP server") + " tool catalog")
    return (
        "<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
        f"<title>{title}</title>"
        "<style>body{font-family:system-ui,Segoe UI,Arial,sans-serif;"
        "max-width:820px;margin:2rem auto;padding:0 1rem;color:#1a1a1a}"
        "pre{white-space:pre-wrap;line-height:1.5}</style></head><body>"
        f"<pre>{body}</pre></body></html>\n"
    )
