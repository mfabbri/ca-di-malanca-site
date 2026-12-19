"""Optional read-only MCP stdio adapter for local editorial previews."""
import argparse
import json
from pathlib import Path
import sys

from .client import ClientError
from .preview import preview_source

_LIMIT = 1_000_000
_TOOL = {"name": "editorial_preview", "description": "Render a local editorial source as JSON.",
         "inputSchema": {"type": "object", "properties": {"source": {"type": "string"}},
                         "required": ["source"], "additionalProperties": False}}


class PreviewAdapter:
    def __init__(self, root):
        self.root = Path(root).resolve(strict=True)
        if not self.root.is_dir():
            raise ValueError("Source root must be a directory")

    def dispatch(self, message):
        if not isinstance(message, dict) or message.get("jsonrpc") != "2.0" or not isinstance(message.get("method"), str):
            return {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid request"}}
        if "id" not in message:
            return None
        ident, method = message["id"], message["method"]
        def error(code, text):
            return {"jsonrpc": "2.0", "id": ident, "error": {"code": code, "message": text}}

        params = message.get("params", {})
        if not isinstance(params, dict):
            return error(-32602, "Invalid params")
        if method == "initialize":
            result = {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}},
                      "serverInfo": {"name": "camalanca-preview", "version": "0.1.0"}}
        elif method == "ping":
            result = {}
        elif method == "tools/list":
            result = {"tools": [_TOOL]}
        elif method == "tools/call":
            args = params.get("arguments")
            if (params.get("name") != "editorial_preview" or not isinstance(args, dict)
                    or set(args) != {"source"} or not isinstance(args["source"], str)):
                return error(-32602, "Invalid tool arguments")
            try:
                relative = Path(args["source"])
                if relative.is_absolute() or ".." in relative.parts:
                    raise ValueError()
                source = (self.root / relative).resolve(strict=True)
                if not source.is_relative_to(self.root) or not source.is_file():
                    raise ValueError()
                content = json.dumps(preview_source(source), ensure_ascii=True)
                result = {"content": [{"type": "text", "text": content}], "isError": False}
            except (OSError, ValueError, RuntimeError, ClientError):
                result = {"content": [{"type": "text", "text": "Source unavailable or invalid."}], "isError": True}
        else:
            return error(-32601, "Method not found")
        return {"jsonrpc": "2.0", "id": ident, "result": result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path, help="Directory of approved local sources")
    args = parser.parse_args()
    adapter = PreviewAdapter(args.root)
    while True:
        line = sys.stdin.buffer.readline(_LIMIT + 1)
        if not line:
            break
        if len(line) > _LIMIT:
            break
        try:
            response = adapter.dispatch(json.loads(line))
        except (ValueError, UnicodeError, RecursionError):
            response = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
        if response is not None:
            print(json.dumps(response, ensure_ascii=True), flush=True)


if __name__ == "__main__":
    main()
