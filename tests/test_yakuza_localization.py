# -*- coding: utf-8 -*-
"""Localization & unified font glyph coverage tests for languages/ja/."""
import pathlib
import re
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent


def test_ja_localization_has_all_17_csvs():
    ja_dir = ROOT / "languages" / "ja"
    csvs = sorted(p.name for p in ja_dir.glob("*.csv"))
    assert len(csvs) == 17


def test_ja_localization_zero_missing_font_glyphs():
    font_xml = ROOT / "Data" / "font_data.xml"
    root = ET.parse(font_xml).getroot()
    glyphs = {int(el.attrib["code"]) for el in root.findall(".//character") if "code" in el.attrib}
    assert len(glyphs) >= 3600

    missing = set()
    for csv_path in sorted((ROOT / "languages" / "ja").glob("*.csv")):
        for ln in csv_path.read_text(encoding="utf-8").splitlines():
            if "|" not in ln:
                continue
            _, val = ln.split("|", 1)
            for ch in val:
                cp = ord(ch)
                if cp < 32 or cp in (0xFEFF, 0x3000):
                    continue
                if cp not in glyphs:
                    missing.add(ch)
    assert not missing, f"Missing Japanese glyphs in Data/font_data.xml: {sorted(missing)}"


def test_ja_localization_no_unbalanced_braces():
    bad = []
    for csv_path in sorted((ROOT / "languages" / "ja").glob("*.csv")):
        for lineno, ln in enumerate(csv_path.read_text(encoding="utf-8").splitlines(), 1):
            if "|" not in ln:
                continue
            key, val = ln.split("|", 1)
            if val.count("{") != val.count("}"):
                bad.append(f"{csv_path.name}:{lineno} ({key})")
    assert not bad, f"Unbalanced placeholder braces: {bad[:10]}"
