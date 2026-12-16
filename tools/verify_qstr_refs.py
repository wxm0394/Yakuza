#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verify quick_strings.txt index integrity, resolved text consistency, and CNS localization coverage.

Usage:
  python3 tools/verify_qstr_refs.py                 # Validate current workspace compiled *.txt
  python3 tools/verify_qstr_refs.py --snapshot out.json
  python3 tools/verify_qstr_refs.py --compare out.json
"""
import argparse
import json
import os
import re
import sys

TAG_QUICK_STRING = 22
OP_NUM_VALUE_BITS = 56
VALUE_MASK = (1 << OP_NUM_VALUE_BITS) - 1
MIN_QSTR_TOKEN = TAG_QUICK_STRING << OP_NUM_VALUE_BITS
MAX_QSTR_TOKEN = ((TAG_QUICK_STRING + 1) << OP_NUM_VALUE_BITS) - 1

BYTECODE_FILES = [
    "conversation.txt",
    "item_kinds1.txt",
    "menus.txt",
    "mission_templates.txt",
    "presentations.txt",
    "scene_props.txt",
    "scripts.txt",
    "simple_triggers.txt",
    "tableau_materials.txt",
    "triggers.txt",
]

# Critical runtime prompts that must resolve cleanly in bytecode and have CNS translations
CRITICAL_CHECKLIST_REFS = {
    "mission_templates.txt": [
        # 1. Underground Arena (opening, forfeit, victory, defeat)
        "qstr_UNDERGROUND_ARENA:_N",
        "qstr_UNDERGROUND_ARENA:_Y",
        "qstr_ARENA_VICTORY__Light",
        "qstr_ARENA_VICTORY__Yakuz",
        "qstr_ARENA_CHAMPION!_You_",
        "qstr_ARENA_DEFEAT:_You_we",
        # 2. Turf Defense (start, back-off, secured, failed)
        "qstr_TURF_DEFENSE:_Rival_",
        "qstr_TURF_DEFENSE:_You_ba",
        "qstr_TURF_SECURED!_Rival_",
        "qstr_TURF_DEFENSE_FAILED:",
    ],
    "scripts.txt": [
        # 3. Finale STORYLINE COMPLETE
        "qstr_STORYLINE_COMPLETE:_Yami",
    ],
    "simple_triggers.txt": [
        # 4. Replacement hit squad #n/3 & cap handoff
        "qstr_OSAKA_1993:_Kurogane_Fi",
        "qstr_OSAKA_1993:_Kurogane_s_",
    ],
    "menus.txt": [
        # Nightlife empty suffix + Aniki ledger recovery
        "qstr_",
        "qstr_ANIKI_KENJI:_No_swea",
    ],
}

INT_RE = re.compile(r"\b1585267\d{12}\b")


def load_quick_strings(repo_dir):
    path = os.path.join(repo_dir, "quick_strings.txt")
    with open(path, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()
    declared = int(lines[0].strip())
    entries = []
    for line in lines[1:]:
        parts = line.split(" ", 1)
        key = parts[0]
        text = parts[1] if len(parts) > 1 else ""
        entries.append((key, text))
    if declared != len(entries):
        raise RuntimeError(
            "quick_strings.txt count mismatch: header=%d, actual=%d"
            % (declared, len(entries))
        )
    return entries


def load_cns_qstrs(repo_dir):
    path = os.path.join(repo_dir, "languages/cns/quick_strings.csv")
    cns = {}
    if not os.path.exists(path):
        return cns
    with open(path, "r", encoding="utf-8-sig") as f:
        for line in f:
            line = line.rstrip("\r\n")
            if "|" in line:
                k, v = line.split("|", 1)
                cns[k] = v
    return cns


def extract_refs(repo_dir, qstrs):
    n_qstr = len(qstrs)
    oob = []
    per_file = {}
    for fn in BYTECODE_FILES:
        full = os.path.join(repo_dir, fn)
        if not os.path.exists(full):
            continue
        with open(full, "r", encoding="utf-8", errors="replace") as f:
            txt = f.read()
        refs = []
        for m in INT_RE.finditer(txt):
            val = int(m.group(0))
            if MIN_QSTR_TOKEN <= val <= MAX_QSTR_TOKEN:
                idx = val & VALUE_MASK
                if idx < 0 or idx >= n_qstr:
                    oob.append((fn, idx))
                else:
                    refs.append({"idx": idx, "key": qstrs[idx][0], "text": qstrs[idx][1]})
        per_file[fn] = refs
    return per_file, oob


def main():
    parser = argparse.ArgumentParser(description="Verify quick_strings.txt references across compiled *.txt files.")
    parser.add_argument("--repo", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    parser.add_argument("--snapshot", help="Write resolved reference snapshot to JSON file")
    parser.add_argument("--compare", help="Compare current resolved texts against a prior JSON snapshot")
    args = parser.parse_args()

    qstrs = load_quick_strings(args.repo)
    cns = load_cns_qstrs(args.repo)
    per_file, oob = extract_refs(args.repo, qstrs)

    errors = []
    if oob:
        for fn, idx in oob:
            errors.append(f"OUT-OF-BOUNDS qstr #{idx} in {fn} (max={len(qstrs)-1})")

    total_refs = sum(len(v) for v in per_file.values())
    print(f"[verify_qstr_refs] quick_strings={len(qstrs)}, scanned_refs={total_refs}, out_of_bounds={len(oob)}")

    # Verify critical checklist prompts exist in expected compiled files and CNS CSV
    for fn, expected_keys in CRITICAL_CHECKLIST_REFS.items():
        found_keys = set(r["key"] for r in per_file.get(fn, []))
        for ek in expected_keys:
            if ek not in found_keys:
                errors.append(f"MISSING expected qstr ref {ek} in {fn}")
            if ek != "qstr_" and ek not in cns:
                errors.append(f"MISSING CNS translation for {ek} in languages/cns/quick_strings.csv")

    if args.snapshot:
        snap = {fn: [r["text"] for r in refs] for fn, refs in per_file.items()}
        with open(args.snapshot, "w", encoding="utf-8") as f:
            json.dump(snap, f, ensure_ascii=False, indent=2)
        print(f"[verify_qstr_refs] Wrote snapshot to {args.snapshot}")

    if args.compare:
        with open(args.compare, "r", encoding="utf-8") as f:
            old_snap = json.load(f)
        drifts = 0
        for fn in sorted(set(old_snap.keys()) | set(per_file.keys())):
            old_texts = old_snap.get(fn, [])
            new_texts = [r["text"] for r in per_file.get(fn, [])]
            if old_texts != new_texts:
                drifts += 1
                print(f"[DIFF] {fn}: old_count={len(old_texts)}, new_count={len(new_texts)}")
                for i, (a, b) in enumerate(zip(old_texts, new_texts)):
                    if a != b:
                        print(f"  pos {i}: OLD={a[:70]!r}  NEW={b[:70]!r}")
                        break
        if drifts == 0:
            print("[verify_qstr_refs] Snapshot comparison: 0 resolved-text drifts.")

    if errors:
        print("\n[FAIL] Quick-string verification errors:")
        for e in errors:
            print("  -", e)
        sys.exit(1)

    print("[PASS] All quick_strings references, critical prompts, and CNS entries verified.")


if __name__ == "__main__":
    main()
