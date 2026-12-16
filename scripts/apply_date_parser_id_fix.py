#!/usr/bin/env python3
"""Extend SDLG date parser to recognize Indonesian month names/abbreviations.

Fixes warnings like:
  Customer Approval Date: format tanggal tidak dikenali (08-Des-2026)

Supports English + Indonesian month names and abbreviations (Mei, Agu/Agus/Agst/Agt,
Okt, Des, Peb, Nop, plus full names like Januari..Desember) and `-`, space, `/`, `.`
separators in named-month dates.
"""
from pathlib import Path
import sys

OLD_MONTH_MAP = (
    "const monthMap = { jan: 1, feb: 2, mar: 3, apr: 4, may: 5, jun: 6, jul: 7, "
    "aug: 8, sep: 9, sept: 9, oct: 10, nov: 11, dec: 12 };"
)

NEW_MONTH_MAP = (
    "const monthMap = { jan: 1, feb: 2, peb: 2, mar: 3, apr: 4, may: 5, mei: 5, "
    "jun: 6, jul: 7, aug: 8, agu: 8, agus: 8, agst: 8, agt: 8, sep: 9, sept: 9, "
    "oct: 10, okt: 10, nov: 11, nop: 11, dec: 12, des: 12 };"
)

OLD_DATE_REGEX_1 = "mt = s.match(/^(\\d{1,2})[-\\s]([A-Za-z]{3,9})[-\\s](\\d{2,4})$/);"
NEW_DATE_REGEX_1 = "mt = s.match(/^(\\d{1,2})[-\\s\\/.]([A-Za-z]{3,10})[-\\s\\/.](\\d{2,4})$/);"

OLD_DATE_REGEX_2 = "mt = s.match(/^([A-Za-z]{3,9})\\s+(\\d{1,2}),?\\s+(\\d{2,4})$/);"
NEW_DATE_REGEX_2 = "mt = s.match(/^([A-Za-z]{3,10})\\s+(\\d{1,2}),?\\s+(\\d{2,4})$/);"


def apply_to_file(path: Path) -> None:
    text = path.read_text(encoding="utf-8", errors="replace")
    changed = False

    if OLD_MONTH_MAP in text:
        text = text.replace(OLD_MONTH_MAP, NEW_MONTH_MAP, 1)
        changed = True
        print(f"date_parser_id_fix: updated monthMap in {path}")
    elif "des: 12" in text and "okt: 10" in text and "mei: 5" in text:
        print(f"date_parser_id_fix: monthMap already updated in {path}")
    else:
        raise SystemExit(f"date_parser_id_fix: monthMap anchor not found in {path}")

    if OLD_DATE_REGEX_1 in text:
        text = text.replace(OLD_DATE_REGEX_1, NEW_DATE_REGEX_1, 1)
        changed = True
        print(f"date_parser_id_fix: updated named-month separator regex in {path}")

    if OLD_DATE_REGEX_2 in text:
        text = text.replace(OLD_DATE_REGEX_2, NEW_DATE_REGEX_2, 1)
        changed = True

    if changed:
        path.write_text(text, encoding="utf-8")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: apply_date_parser_id_fix.py <html_file> [...]")
    for arg in sys.argv[1:]:
        p = Path(arg)
        if p.exists():
            apply_to_file(p)


if __name__ == "__main__":
    main()
