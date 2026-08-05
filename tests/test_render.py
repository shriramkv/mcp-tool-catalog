from mcp_tool_catalog.render import to_markdown, to_html

SURFACE = {
    "server": {"name": "demo", "version": "1.0"},
    "protocolVersion": "2025-06-18",
    "tools": [{
        "name": "get_forecast",
        "description": "Return a forecast.",
        "inputSchema": {"type": "object",
                        "properties": {"city": {"type": "string",
                                                "description": "City name"}},
                        "required": ["city"]},
    }],
}


def test_markdown_has_sections():
    md = to_markdown(SURFACE)
    assert "# demo — tool catalog" in md
    assert "## `get_forecast`" in md
    assert "| `city` | string | yes |" in md


def test_html_wraps_markdown():
    h = to_html(SURFACE)
    assert h.startswith("<!doctype html>")
    assert "demo tool catalog" in h


def test_no_params_tool():
    surface = {"server": {"name": "x"}, "tools": [
        {"name": "ping", "description": "", "inputSchema": {"type": "object"}}]}
    md = to_markdown(surface)
    assert "_No parameters._" in md
