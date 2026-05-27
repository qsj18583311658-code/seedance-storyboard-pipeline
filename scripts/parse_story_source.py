#!/usr/bin/env python3
"""Normalize script files into text for storyboard analysis.

Supported inputs: .md, .txt, .csv, .tsv, .xlsx, .xls.
The script intentionally emits Markdown-like text so a model can analyze it.
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import os
import sys
from pathlib import Path
from typing import Iterable


TEXT_EXTS = {".md", ".txt"}
CSV_EXTS = {".csv", ".tsv"}
EXCEL_EXTS = {".xlsx", ".xls"}
BUNDLED_PYTHON = Path("/Users/qumo/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3")


def read_text(path: Path) -> str:
    for encoding in ("utf-8", "utf-8-sig", "gb18030"):
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue
    return path.read_text(errors="replace")


def trim_cell(value: object, limit: int = 180) -> str:
    if value is None:
        return ""
    text = html.unescape(str(value)).strip()
    text = " ".join(text.split())
    if len(text) > limit:
        return text[: limit - 1] + "..."
    return text


def rows_to_markdown(rows: Iterable[list[str]], max_rows: int) -> str:
    lines: list[str] = []
    for idx, row in enumerate(rows):
        if idx >= max_rows:
            lines.append(f"\n... truncated at {max_rows} rows ...")
            break
        cells = [trim_cell(cell) for cell in row]
        if not any(cells):
            continue
        lines.append(f"Row {idx + 1}: " + " | ".join(cells))
    return "\n".join(lines)


def read_delimited(path: Path, max_rows: int) -> str:
    delimiter = "\t" if path.suffix.lower() == ".tsv" else ","
    text = read_text(path)
    sample = text[:4096]
    try:
        dialect = csv.Sniffer().sniff(sample)
    except csv.Error:
        dialect = csv.excel_tab if delimiter == "\t" else csv.excel
    rows = csv.reader(text.splitlines(), dialect)
    return rows_to_markdown(rows, max_rows)


def read_xlsx_openpyxl(path: Path, max_rows: int) -> str:
    try:
        import openpyxl  # type: ignore
    except ImportError as exc:
        raise RuntimeError("openpyxl is required for .xlsx files") from exc

    workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)
    sections: list[str] = []
    for sheet in workbook.worksheets:
        rows = ([trim_cell(cell) for cell in row] for row in sheet.iter_rows(values_only=True))
        body = rows_to_markdown(rows, max_rows)
        if body:
            sections.append(f"## Sheet: {sheet.title}\n{body}")
    return "\n\n".join(sections)


def read_excel_pandas(path: Path, max_rows: int) -> str:
    try:
        import pandas as pd  # type: ignore
    except ImportError as exc:
        raise RuntimeError("pandas with an Excel engine is required for .xls files") from exc

    try:
        sheets = pd.read_excel(path, sheet_name=None, nrows=max_rows, dtype=str)
    except Exception as exc:
        raise RuntimeError(
            ".xls parsing requires an installed pandas Excel engine such as xlrd. "
            "If parsing fails, export the script as .xlsx or .csv and retry."
        ) from exc
    sections: list[str] = []
    for name, frame in sheets.items():
        frame = frame.fillna("")
        rows = [list(frame.columns)] + frame.astype(str).values.tolist()
        body = rows_to_markdown(rows, max_rows + 1)
        if body:
            sections.append(f"## Sheet: {name}\n{body}")
    return "\n\n".join(sections)


def parse_file(path: Path, max_rows: int) -> dict[str, object]:
    suffix = path.suffix.lower()
    if suffix in TEXT_EXTS:
        content = read_text(path)
    elif suffix in CSV_EXTS:
        content = read_delimited(path, max_rows)
    elif suffix == ".xlsx":
        content = read_xlsx_openpyxl(path, max_rows)
    elif suffix == ".xls":
        content = read_excel_pandas(path, max_rows)
    else:
        raise ValueError(f"Unsupported file type: {suffix}")

    return {
        "source": str(path),
        "type": suffix.lstrip("."),
        "characters": len(content),
        "content": content,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Normalize story/script files for analysis.")
    parser.add_argument("file", type=Path, help="Path to .md/.txt/.csv/.tsv/.xlsx/.xls")
    parser.add_argument("--max-rows", type=int, default=200, help="Maximum rows per sheet/table")
    parser.add_argument("--json", action="store_true", help="Emit JSON instead of readable text")
    args = parser.parse_args()

    if not args.file.exists():
        print(f"File not found: {args.file}", file=sys.stderr)
        return 2

    if (
        args.file.suffix.lower() in EXCEL_EXTS
        and BUNDLED_PYTHON.exists()
        and Path(sys.executable).resolve() != BUNDLED_PYTHON.resolve()
        and os.environ.get("SEEDANCE_STORY_SOURCE_NO_REEXEC") != "1"
    ):
        env = os.environ.copy()
        env["SEEDANCE_STORY_SOURCE_NO_REEXEC"] = "1"
        os.execve(str(BUNDLED_PYTHON), [str(BUNDLED_PYTHON), __file__, *sys.argv[1:]], env)

    try:
        result = parse_file(args.file, args.max_rows)
    except Exception as exc:
        print(f"Failed to parse {args.file}: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"# Parsed source: {result['source']}")
        print(f"# Type: {result['type']}")
        print(f"# Characters: {result['characters']}")
        print()
        print(result["content"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
