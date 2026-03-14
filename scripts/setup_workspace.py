#!/usr/bin/env python3

import html
import json
import re
import sys
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


ROOT_DRIVE_FOLDER_ID = "1Elnuj6n7QDazhmSsgCMkL1g9UOBTEdkQ"
SCHEMA_PAGE_ID = "32198e65-7edb-80f2-8ed6-fdb4560ba040"
USER_AGENT = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"

ROOT = Path(__file__).resolve().parents[1]
TEST_DATA_DIR = ROOT / "test_data"
OUTPUT_DIR = ROOT / "output"
SCHEMA_PATH = ROOT / "entity-json-structure.md"

FOLDER_RE = re.compile(
    r'https://drive\.google\.com/drive/folders/([^"]+)"[^>]*>.*?<div class="flip-entry-title">([^<]+)</div>',
    re.S,
)
FILE_RE = re.compile(
    r'https://drive\.google\.com/file/d/([^/]+)/view[^"]*"[^>]*>.*?<div class="flip-entry-title">([^<]+)</div>',
    re.S,
)


def fetch_bytes(url: str, *, data: bytes | None = None, content_type: str | None = None) -> bytes:
    headers = {"User-Agent": USER_AGENT}
    if content_type:
        headers["Content-Type"] = content_type
    request = Request(url, data=data, headers=headers)

    for attempt in range(3):
        try:
            with urlopen(request, timeout=60) as response:
                return response.read()
        except (HTTPError, URLError, TimeoutError):
            if attempt == 2:
                raise
            time.sleep(1 + attempt)

    raise RuntimeError(f"failed to fetch {url}")


def fetch_text(url: str) -> str:
    return fetch_bytes(url).decode("utf-8", errors="replace")


def fetch_json(url: str, payload: dict) -> dict:
    body = json.dumps(payload).encode("utf-8")
    raw = fetch_bytes(url, data=body, content_type="application/json")
    return json.loads(raw.decode("utf-8"))


def parse_entries(html_text: str, pattern: re.Pattern[str]) -> list[tuple[str, str]]:
    entries: list[tuple[str, str]] = []
    for file_id, name in pattern.findall(html_text):
        entries.append((file_id, html.unescape(name.strip())))
    return entries


def download_file(file_id: str, destination: Path) -> None:
    url = "https://drive.google.com/uc?" + urlencode({"export": "download", "id": file_id})
    destination.write_bytes(fetch_bytes(url))


def render_table(block: dict, blocks: dict) -> str:
    column_order = block.get("format", {}).get("table_block_column_order", [])
    rows: list[list[str]] = []

    for row_id in block.get("content", []):
        row = blocks[row_id]["value"]
        props = row.get("properties", {})
        cells = []
        for column_id in column_order:
            cell_parts = props.get(column_id, [])
            text = " ".join(part[0] for part in cell_parts).strip()
            text = text.replace("\n", "<br>")
            cells.append(text)
        rows.append(cells)

    if not rows:
        return ""

    header = rows[0]
    separator = ["---"] * len(header)
    lines = [
        "| " + " | ".join(cell.replace("|", "\\|") for cell in header) + " |",
        "| " + " | ".join(separator) + " |",
    ]

    for row in rows[1:]:
        lines.append("| " + " | ".join(cell.replace("|", "\\|") for cell in row) + " |")

    return "\n".join(lines)


def render_block(block_id: str, blocks: dict, depth: int = 0) -> list[str]:
    block_entry = blocks.get(block_id)
    if not block_entry:
        return []

    block = block_entry["value"]
    block_type = block.get("type")
    title_parts = block.get("properties", {}).get("title", [])
    text = "".join(part[0] for part in title_parts).strip()
    lines: list[str] = []

    if block_type == "header":
        lines.append(f"# {text}")
    elif block_type == "sub_header":
        lines.append(f"## {text}")
    elif block_type == "sub_sub_header":
        lines.append(f"### {text}")
    elif block_type == "bulleted_list":
        indent = "  " * depth
        lines.append(f"{indent}- {text}")
    elif block_type == "code":
        lines.append("```")
        lines.append(text)
        lines.append("```")
    elif block_type == "table":
        table_md = render_table(block, blocks)
        if table_md:
            lines.append(table_md)
    elif block_type == "toggle":
        label = text or "Details"
        lines.append(f"### {label}")
    elif block_type == "text":
        if text:
            lines.append(text)

    for child_id in block.get("content", []):
        child_entry = blocks.get(child_id)
        if not child_entry:
            continue
        child_type = child_entry["value"].get("type")
        child_depth = depth + 1 if block_type == "toggle" and child_type == "bulleted_list" else depth
        child_lines = render_block(child_id, blocks, child_depth)
        if child_lines:
            lines.extend(child_lines)

    return lines


def export_schema_page() -> None:
    data = fetch_json(
        "https://www.notion.so/api/v3/loadCachedPageChunk",
        {
            "pageId": SCHEMA_PAGE_ID,
            "limit": 100,
            "cursor": {"stack": []},
            "chunkNumber": 0,
            "verticalColumns": False,
        },
    )
    blocks = data["recordMap"]["block"]
    page = blocks[SCHEMA_PAGE_ID]["value"]
    title = "".join(part[0] for part in page.get("properties", {}).get("title", [])).strip()

    lines = [f"# {title}", ""]
    for child_id in page.get("content", []):
        block_lines = render_block(child_id, blocks)
        if block_lines:
            lines.extend(block_lines)
            lines.append("")

    SCHEMA_PATH.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def sync_test_data() -> None:
    TEST_DATA_DIR.mkdir(exist_ok=True)
    root_html = fetch_text(
        f"https://drive.google.com/embeddedfolderview?id={ROOT_DRIVE_FOLDER_ID}#list"
    )
    folders = parse_entries(root_html, FOLDER_RE)

    for folder_id, folder_name in folders:
        folder_dir = TEST_DATA_DIR / folder_name
        folder_dir.mkdir(exist_ok=True)

        folder_html = fetch_text(
            f"https://drive.google.com/embeddedfolderview?id={folder_id}#list"
        )
        files = parse_entries(folder_html, FILE_RE)

        for file_id, file_name in files:
            destination = folder_dir / file_name
            if destination.exists() and destination.stat().st_size > 0:
                continue
            print(f"downloading {folder_name}/{file_name}", file=sys.stderr)
            download_file(file_id, destination)


def main() -> int:
    OUTPUT_DIR.mkdir(exist_ok=True)
    sync_test_data()
    export_schema_page()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
