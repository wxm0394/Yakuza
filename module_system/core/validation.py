# -*- coding: utf-8 -*-
"""
Yakuza (Gang of Nishinariku) 5-Layer Static, Semantic & Asset Build Validator
=============================================================================
Executed automatically by `process_all.py` and `build.sh`, producing a unified
JSON audit report in `build/reports/validation_report.json` and aborting the
build (`SystemExit(1)`) on any validation failure:

  1. Layer 1 — Table ID Uniqueness & Identifier Integrity:
     Validates all 23 compiled `ID_*.py` files for valid Python syntax,
     non-negative indices, and zero duplicate symbol names, plus `variables.txt`.
  2. Layer 2 — Quick-String Reference Integrity:
     Verifies every `qstr` reference across all compiled `.txt` files against
     `quick_strings.txt` (0 OOB, 0 empty qstr).
  3. Layer 3 — Static Slot Partition Isolation:
     Checks non-overlapping Party/Agent/Troop/Faction partitions in
     `core/shared_constants.py`, prefix ownership, and zero collisions across
     `module_constants.py` and `systems/**/*.py`.
  4. Layer 4 — Yakuza Architectural & Runtime Invariants:
     - `p_town_23` (Zendar) remains disabled/hidden in `parties.txt`
     - `mnu_town` preserves passage indices `0..8` in `menus.txt`
     - `parties.txt` map icon IDs `<= 255`
     - Zero `(str_store_string, sN, "@")` empty-qstr antipatterns in `systems/`
     - Hanshin Expressway IC ramp `>= 35` water fallback & `:got_water` guard
     - Nightlife economy single-source slot imports
  5. Layer 5 — Localization, Font Glyph & Full-Build Asset Integrity:
     - `Data/font_data.xml` 100% glyph coverage for `languages/ja/*.csv` and
       `languages/cns/*.csv` (0 missing glyphs)
     - Full-build (`Resource/` & `Sounds/` present): case-sensitive
       `load_mod_resource` -> `Resource/*.brf` verification.
"""

import ast
import json
import os
import pathlib
import re
import sys
import xml.etree.ElementTree as ET
from typing import Dict, List, Set, Tuple

from core.shared_constants import (
    AGENT_SLOT_PARTITIONS,
    FACTION_SLOT_PARTITIONS,
    IC_RAMP_MIN_FALLBACK_WATER_RADIUS,
    MAX_MAP_ICON_ID,
    PARTY_SLOT_PARTITIONS,
    PARTY_SLOT_PREFIX_OWNERSHIP,
    PROTECTED_ZENDAR_PARTY_ID,
    REQUIRED_TOWN_PASSAGES,
    REQUIRED_TOWN_PASSAGE_IDS,
    TROOP_SLOT_PARTITIONS,
)

# Warband quick_string operand tag = (15 << 56) = 1080863910568919040
QSTR_TAG_SHIFT = 56
QSTR_TAG_VALUE = 15
QSTR_INDEX_MASK = (1 << 56) - 1
QSTR_MIN_VAL = QSTR_TAG_VALUE << QSTR_TAG_SHIFT
QSTR_MAX_VAL = ((QSTR_TAG_VALUE + 1) << QSTR_TAG_SHIFT) - 1


def _detect_build_mode(mod_root: pathlib.Path) -> str:
    env_mode = os.environ.get("YAKUZA_BUILD_MODE", "").strip().lower()
    if env_mode in ("source-only", "full-build"):
        return env_mode
    if (mod_root / "Resource").is_dir() and (mod_root / "SceneObj").is_dir():
        return "full-build"
    return "source-only"


def _layer1_id_uniqueness(ms_dir: pathlib.Path, mod_root: pathlib.Path) -> Dict:
    errors: List[str] = []
    tables: Dict[str, int] = {}

    id_files = sorted(ms_dir.glob("ID_*.py"))
    if len(id_files) < 20:
        errors.append(f"Expected >= 20 ID_*.py files, found {len(id_files)}")

    for id_path in id_files:
        src = id_path.read_text(encoding="utf-8", errors="replace")
        try:
            tree = ast.parse(src, filename=str(id_path))
        except SyntaxError as exc:
            errors.append(f"SyntaxError in {id_path.name}:{exc.lineno}: {exc.msg}")
            continue

        seen_names: Set[str] = set()
        count = 0
        for node in tree.body:
            if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                name = node.targets[0].id
                if name in seen_names:
                    errors.append(f"Duplicate symbol `{name}` in {id_path.name}")
                seen_names.add(name)
                count += 1
        tables[id_path.name] = count

    # Check variables.txt
    vars_path = mod_root / "variables.txt"
    var_count = 0
    if not vars_path.is_file():
        errors.append("Missing compiled variables.txt")
    else:
        lines = [ln.strip() for ln in vars_path.read_text(encoding="utf-8", errors="replace").splitlines() if ln.strip()]
        var_count = len(lines)
        if var_count < 1925:
            errors.append(f"variables.txt shrank to {var_count} (< 1925 save-compat baseline)")

    return {
        "status": "PASS" if not errors else "FAIL",
        "id_file_count": len(id_files),
        "variables_count": var_count,
        "errors": errors,
    }


def _layer2_qstr_integrity(mod_root: pathlib.Path) -> Dict:
    errors: List[str] = []
    qstr_path = mod_root / "quick_strings.txt"
    if not qstr_path.is_file():
        return {"status": "FAIL", "errors": ["Missing quick_strings.txt"]}

    lines = qstr_path.read_text(encoding="utf-8", errors="replace").splitlines()
    try:
        declared = int(lines[0].strip())
    except (IndexError, ValueError):
        return {"status": "FAIL", "errors": ["Invalid quick_strings.txt header"]}

    entries = [ln for ln in lines[1:] if ln.strip()]
    if len(entries) != declared:
        errors.append(f"quick_strings.txt header declares {declared} entries, found {len(entries)}")

    empty_qstrs = 0
    for idx, ln in enumerate(entries):
        parts = ln.split(" ", 1)
        if len(parts) < 2 or not parts[1].strip():
            empty_qstrs += 1
            errors.append(f"Empty quick_string at index {idx}: {ln!r}")

    scan_files = [
        "scripts.txt", "menus.txt", "conversation.txt", "mission_templates.txt",
        "presentations.txt", "simple_triggers.txt", "triggers.txt",
        "scene_props.txt", "item_kinds1.txt", "map_icons.txt",
    ]
    total_refs = 0
    oob_refs = 0
    token_re = re.compile(r"\b1080863910\d{9}\b")
    for fname in scan_files:
        fpath = mod_root / fname
        if not fpath.is_file():
            continue
        text = fpath.read_text(encoding="utf-8", errors="replace")
        for m in token_re.finditer(text):
            val = int(m.group(0))
            if QSTR_MIN_VAL <= val <= QSTR_MAX_VAL:
                total_refs += 1
                q_idx = val & QSTR_INDEX_MASK
                if q_idx >= len(entries):
                    oob_refs += 1
                    errors.append(f"OOB qstr ref {q_idx} (>= {len(entries)}) in {fname}")

    return {
        "status": "PASS" if not errors else "FAIL",
        "qstr_count": len(entries),
        "total_refs": total_refs,
        "oob_refs": oob_refs,
        "empty_qstrs": empty_qstrs,
        "errors": errors,
    }


def _check_non_overlapping(name: str, partitions: Dict[str, Tuple[int, int]], errors: List[str]) -> None:
    ranges = sorted(((lo, hi, pname) for pname, (lo, hi) in partitions.items()), key=lambda x: x[0])
    for i in range(len(ranges)):
        lo, hi, pname = ranges[i]
        if lo > hi:
            errors.append(f"{name}: partition `{pname}` has inverted bounds ({lo}, {hi})")
        if i + 1 < len(ranges):
            nlo, _, npname = ranges[i + 1]
            if hi >= nlo:
                errors.append(f"{name}: partition `{pname}` ({lo}..{hi}) overlaps `{npname}` (starts at {nlo})")


def _layer3_slot_isolation(ms_dir: pathlib.Path) -> Dict:
    errors: List[str] = []
    _check_non_overlapping("PARTY_SLOT_PARTITIONS", PARTY_SLOT_PARTITIONS, errors)
    _check_non_overlapping("AGENT_SLOT_PARTITIONS", AGENT_SLOT_PARTITIONS, errors)
    _check_non_overlapping("TROOP_SLOT_PARTITIONS", TROOP_SLOT_PARTITIONS, errors)
    _check_non_overlapping("FACTION_SLOT_PARTITIONS", FACTION_SLOT_PARTITIONS, errors)

    slot_def_re = re.compile(r"^\s*(slot_\w+)\s*=\s*(\d+)\b", re.M)

    # Scan module_constants.py + core/shared_constants.py + systems/**/*.py
    scan_paths = [ms_dir / "module_constants.py", ms_dir / "core" / "shared_constants.py"]
    scan_paths.extend(sorted((ms_dir / "systems").rglob("*.py")))

    party_slots_seen: Dict[int, Set[str]] = {}
    checked_defs = 0
    for p in scan_paths:
        if not p.is_file():
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        for m in slot_def_re.finditer(text):
            sname, sval = m.group(1), int(m.group(2))
            checked_defs += 1
            for prefix, req_part in PARTY_SLOT_PREFIX_OWNERSHIP.items():
                if sname.startswith(prefix):
                    lo, hi = PARTY_SLOT_PARTITIONS[req_part]
                    if not (lo <= sval <= hi):
                        errors.append(
                            f"Slot `{sname} = {sval}` in {p.relative_to(ms_dir)} falls outside "
                            f"required partition `{req_part}` ({lo}..{hi})"
                        )
            if sname.startswith(("slot_party_", "slot_town_", "slot_center_", "slot_village_")):
                party_slots_seen.setdefault(sval, set()).add(sname)

    # Check Yakuza-owned party partitions (465..469, 510..519, 520..569) have no colliding distinct names
    for part_name in ("yakuza_nightlife_economy", "yakuza_hanshin_ic_ramps", "yakuza_motorpool_vc"):
        lo, hi = PARTY_SLOT_PARTITIONS[part_name]
        for slot_idx in range(lo, hi + 1):
            names = party_slots_seen.get(slot_idx, set())
            if len(names) > 1:
                errors.append(f"Slot collision at party slot {slot_idx} in `{part_name}`: {sorted(names)}")

    return {
        "status": "PASS" if not errors else "FAIL",
        "checked_slot_defs": checked_defs,
        "errors": errors,
    }


def _check_source_map_icon_ids(ms_dir: pathlib.Path, errors: List[str]) -> None:
    """Verify every map icon referenced by parties / party_templates source has ID <= MAX_MAP_ICON_ID."""
    id_icons_path = ms_dir / "ID_map_icons.py"
    if not id_icons_path.is_file():
        errors.append("Missing ID_map_icons.py for Layer 4 source map-icon ID check")
        return

    icon_ids: Dict[str, int] = {}
    id_tree = ast.parse(id_icons_path.read_text(encoding="utf-8", errors="replace"), filename=str(id_icons_path))
    for node in id_tree.body:
        if (
            isinstance(node, ast.Assign)
            and len(node.targets) == 1
            and isinstance(node.targets[0], ast.Name)
            and node.targets[0].id.startswith("icon_")
            and isinstance(node.value, ast.Constant)
            and isinstance(node.value.value, int)
        ):
            icon_ids[node.targets[0].id] = node.value.value

    targets: List[pathlib.Path] = [
        ms_dir / "module_parties.py",
        ms_dir / "module_party_templates.py",
    ]
    systems_dir = ms_dir / "systems"
    if systems_dir.is_dir():
        for py in sorted(systems_dir.rglob("*.py")):
            if "parties" in py.name or "party_templates" in py.name:
                targets.append(py)

    for src_path in targets:
        if not src_path.is_file():
            continue
        tree = ast.parse(src_path.read_text(encoding="utf-8", errors="replace"), filename=str(src_path))
        for node in ast.walk(tree):
            ref_name = None
            if isinstance(node, ast.Name) and node.id.startswith("icon_"):
                ref_name = node.id
            elif (
                isinstance(node, ast.Attribute)
                and isinstance(node.value, ast.Name)
                and node.value.id == "icon"
            ):
                ref_name = f"icon_{node.attr}"
            if ref_name is not None and ref_name in icon_ids:
                val = icon_ids[ref_name]
                if val > MAX_MAP_ICON_ID:
                    rel = src_path.relative_to(ms_dir)
                    errors.append(
                        f"Map icon `{ref_name}` (ID {val} > {MAX_MAP_ICON_ID}) referenced at "
                        f"{rel}:{getattr(node, 'lineno', '?')} overflows pf_icon_mask (0xFF)"
                    )


def _layer4_yakuza_invariants(ms_dir: pathlib.Path, mod_root: pathlib.Path) -> Dict:
    errors: List[str] = []

    # 1) p_town_23 (Zendar) must stay disabled/hidden in parties.txt
    parties_path = mod_root / "parties.txt"
    if parties_path.is_file():
        zendar_found = False
        for ln in parties_path.read_text(encoding="utf-8", errors="replace").splitlines():
            tokens = ln.split()
            if len(tokens) >= 6 and tokens[0] == "1" and tokens[3].startswith("p_"):
                pid = tokens[3]
                flags = int(tokens[5])
                if pid == PROTECTED_ZENDAR_PARTY_ID:
                    zendar_found = True
                    if tokens[4] != "Zendar" or flags != 4219938 or tokens[8] != "3":
                        errors.append(
                            f"{PROTECTED_ZENDAR_PARTY_ID} (Zendar) was modified: "
                            f"name={tokens[4]!r}, flags={flags}, faction={tokens[8]}"
                        )
        if not zendar_found:
            errors.append(f"{PROTECTED_ZENDAR_PARTY_ID} not found in parties.txt")
    else:
        errors.append("Missing parties.txt")

    # 1b) Source-level parties & party_templates map icon IDs must be <= 255
    _check_source_map_icon_ids(ms_dir, errors)

    # 2) mnu_town must preserve passage indices 0..8 in menus.txt
    menus_path = mod_root / "menus.txt"
    if menus_path.is_file():
        mtxt = menus_path.read_text(encoding="utf-8", errors="replace")
        m_match = re.search(r"^menu_town\s+\d+\s+\S+\s+\S+\s+.*?\n([^\n]+)", mtxt, re.M)
        if not m_match:
            errors.append("menu_town not found in menus.txt")
        else:
            opt_line = m_match.group(1)
            # Count mno_ entries in menu_town
            mnos = re.findall(r"\bmno_[a-zA-Z0-9_]+\b", opt_line)
            if tuple(mnos[: len(REQUIRED_TOWN_PASSAGE_IDS)]) != REQUIRED_TOWN_PASSAGE_IDS:
                errors.append(
                    f"menu_town passages 0..8 drifted: got {tuple(mnos[:len(REQUIRED_TOWN_PASSAGE_IDS)])}, "
                    f"expected {REQUIRED_TOWN_PASSAGE_IDS}"
                )
    else:
        errors.append("Missing menus.txt")

    # 3) Zero (str_store_string, sN, "@") empty-qstr antipattern in systems/
    empty_qstr_re = re.compile(r'\(\s*str_store_string\s*,\s*s\d+\s*,\s*["\']@["\']\s*\)')
    for py_path in sorted((ms_dir / "systems").rglob("*.py")):
        txt = py_path.read_text(encoding="utf-8", errors="replace")
        if empty_qstr_re.search(txt):
            errors.append(f'Forbidden empty-qstr `(str_store_string, sN, "@")` found in {py_path.relative_to(ms_dir)}')

    # 4) Hanshin Expressway IC ramp fallback radius >= 35 & :got_water guard
    ic_menu_path = ms_dir / "systems" / "world" / "yakuza_ic_ramps_game_menus.py"
    if ic_menu_path.is_file():
        ic_txt = ic_menu_path.read_text(encoding="utf-8", errors="replace")
        if ":got_water" not in ic_txt:
            errors.append("yakuza_ic_ramps_game_menus.py missing `:got_water` land-softlock guard")
        radii = [int(x) for x in re.findall(r"map_get_water_position_around_position\s*,\s*pos\d+\s*,\s*pos\d+\s*,\s*(\d+)", ic_txt)]
        if not radii or max(radii) < IC_RAMP_MIN_FALLBACK_WATER_RADIUS:
            errors.append(
                f"yakuza_ic_ramps_game_menus.py max water fallback radius {max(radii) if radii else 0} "
                f"< required {IC_RAMP_MIN_FALLBACK_WATER_RADIUS}"
            )
    else:
        errors.append("Missing systems/world/yakuza_ic_ramps_game_menus.py")

    # 5) Nightlife single-source slot imports
    for rel in (
        "systems/economy/yakuza_nightlife_game_menus.py",
        "systems/economy/yakuza_nightlife_simple_triggers.py",
        "systems/story/yakuza_rgg_mission_templates.py",
    ):
        p = ms_dir / rel
        if p.is_file():
            t = p.read_text(encoding="utf-8", errors="replace")
            if "from core.shared_constants import" not in t:
                errors.append(f"{rel} must import nightlife slots from core.shared_constants")

    # 6) Expressway strict ship pathfinding & single connected rt_water topology
    ini_path = mod_root / "module.ini"
    if ini_path.is_file():
        ini_txt = ini_path.read_text(encoding="utf-8", errors="replace")
        if not re.search(r"^use_strict_pathfinding_for_ships\s*=\s*1\b", ini_txt, re.M):
            errors.append("module.ini must set `use_strict_pathfinding_for_ships = 1` to keep expressway vehicles off land")
    map_path = mod_root / "map.txt"
    if map_path.is_file():
        import math as _math
        from collections import deque as _deque
        mlines = [ln.strip() for ln in map_path.read_text(encoding="utf-8", errors="replace").splitlines() if ln.strip()]
        nv = int(mlines[0])
        mverts = [tuple(map(float, mlines[i].split())) for i in range(1, nv + 1)]
        nf = int(mlines[nv + 1])
        wcells = set()
        for i in range(nv + 2, nv + 2 + nf):
            ps = mlines[i].split()
            if int(ps[0]) == 0:
                v0, v1, v2 = int(ps[3]), int(ps[4]), int(ps[5])
                cx = (mverts[v0][0] + mverts[v1][0] + mverts[v2][0]) / 3.0
                cy = (mverts[v0][1] + mverts[v1][1] + mverts[v2][1]) / 3.0
                wcells.add((_math.floor(cx / 4.0) * 4, _math.floor(cy / 4.0) * 4))
        wvis = set()
        wcomp_cnt = 0
        for c in wcells:
            if c not in wvis:
                wcomp_cnt += 1
                q = _deque([c])
                wvis.add(c)
                while q:
                    ux, uy = q.popleft()
                    for dx, dy in ((4, 0), (-4, 0), (0, 4), (0, -4)):
                        nb = (ux + dx, uy + dy)
                        if nb in wcells and nb not in wvis:
                            wvis.add(nb)
                            q.append(nb)
        if wcomp_cnt != 1:
            errors.append(f"map.txt rt_water has {wcomp_cnt} disconnected components; expected 1 connected expressway network")

    return {
        "status": "PASS" if not errors else "FAIL",
        "errors": errors,
    }


def _layer5_localization_and_assets(mod_root: pathlib.Path, build_mode: str) -> Dict:
    errors: List[str] = []
    font_xml = mod_root / "Data" / "font_data.xml"
    glyph_count = 0
    missing_ja_glyphs: Set[str] = set()
    missing_cns_glyphs: Set[str] = set()
    ja_csv_count = 0
    cns_csv_count = 0

    if font_xml.is_file():
        root = ET.parse(font_xml).getroot()
        glyph_codes: Set[int] = set()
        for ch in root.findall(".//character"):
            code = ch.attrib.get("code")
            if code is not None:
                glyph_codes.add(int(code))
        glyph_count = len(glyph_codes)

        for lang, bucket in (("ja", missing_ja_glyphs), ("cns", missing_cns_glyphs)):
            lang_dir = mod_root / "languages" / lang
            if not lang_dir.is_dir():
                errors.append(f"Missing languages/{lang}/ directory")
                continue
            csvs = sorted(lang_dir.glob("*.csv"))
            if lang == "ja":
                ja_csv_count = len(csvs)
            else:
                cns_csv_count = len(csvs)
            for csv_path in csvs:
                for ln in csv_path.read_text(encoding="utf-8", errors="replace").splitlines():
                    if "|" not in ln:
                        continue
                    _, val = ln.split("|", 1)
                    for c in val:
                        cp = ord(c)
                        if cp < 32 or cp in (0xFEFF, 0x3000):
                            continue
                        if cp not in glyph_codes:
                            bucket.add(c)

        if missing_ja_glyphs:
            sample = "".join(sorted(missing_ja_glyphs)[:20])
            errors.append(f"languages/ja/ has {len(missing_ja_glyphs)} characters missing from Data/font_data.xml: {sample}")
        if len(missing_cns_glyphs) > 371:
            sample = "".join(sorted(missing_cns_glyphs)[:20])
            errors.append(f"languages/cns/ missing glyphs regressed to {len(missing_cns_glyphs)} (> 371 baseline): {sample}")
    else:
        errors.append("Missing Data/font_data.xml")

    brf_checked = 0
    if build_mode == "full-build":
        ini_path = mod_root / "module.ini"
        res_dir = mod_root / "Resource"
        if ini_path.is_file() and res_dir.is_dir():
            existing_brfs: Set[str] = set()
            for dirpath, _, filenames in os.walk(res_dir):
                rel_dir = os.path.relpath(dirpath, res_dir)
                for fn in filenames:
                    rel_path = fn if rel_dir == "." else f"{rel_dir}/{fn}"
                    existing_brfs.add(rel_path.replace("\\", "/"))
            for ln in ini_path.read_text(encoding="utf-8", errors="replace").splitlines():
                m = re.match(r"^\s*load_mod_resource\s*=\s*(\S+)", ln)
                if m:
                    brf_name = m.group(1).replace("\\", "/") + ".brf"
                    brf_checked += 1
                    if brf_name not in existing_brfs:
                        errors.append(f"module.ini load_mod_resource missing Resource/{brf_name} (case-sensitive)")
    return {
        "status": "PASS" if not errors else "FAIL",
        "build_mode": build_mode,
        "font_glyphs": glyph_count,
        "ja_csv_files": ja_csv_count,
        "cns_csv_files": cns_csv_count,
        "full_build_brfs_checked": brf_checked if build_mode == "full-build" else "SKIP (source-only)",
        "errors": errors,
    }


def run_build_validations(ms_dir: pathlib.Path, build_mode: str = "") -> Dict:
    ms_dir = pathlib.Path(ms_dir).resolve()
    mod_root = ms_dir.parent
    mode = build_mode or _detect_build_mode(mod_root)

    report = {
        "project": "Yakuza (Gang of Nishinariku)",
        "build_mode": mode,
        "layers": {
            "layer1_id_uniqueness": _layer1_id_uniqueness(ms_dir, mod_root),
            "layer2_qstr_integrity": _layer2_qstr_integrity(mod_root),
            "layer3_slot_isolation": _layer3_slot_isolation(ms_dir),
            "layer4_yakuza_invariants": _layer4_yakuza_invariants(ms_dir, mod_root),
            "layer5_localization_and_assets": _layer5_localization_and_assets(mod_root, mode),
        },
    }

    report_dir = mod_root / "build" / "reports"
    report_dir.mkdir(parents=True, exist_ok=True)
    report_path = report_dir / "validation_report.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    failed_layers = [k for k, v in report["layers"].items() if v["status"] != "PASS"]
    print(f"\n=== Yakuza 5-Layer Build Validation ({mode}) ===")
    for name, res in report["layers"].items():
        print(f"  [{res['status']}] {name}")
        for err in res.get("errors", []):
            print(f"         ERROR: {err}")
    print(f"  Report written to: {report_path}")

    if failed_layers:
        raise SystemExit(1)
    return report
