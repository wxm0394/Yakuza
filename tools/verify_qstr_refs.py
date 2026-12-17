#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verify quick_strings.txt index integrity, resolved-text consistency, and CNS coverage.

Usage:
  python3 tools/verify_qstr_refs.py                                  # Validate bounds + regression checklist
  python3 tools/verify_qstr_refs.py --snapshot before.json           # Snapshot current resolved texts only (exit 0)
  python3 tools/verify_qstr_refs.py --compare before.json            # SequenceMatcher diff report (no PASS on drift)
  python3 tools/verify_qstr_refs.py --compare before.json --strict   # Exit non-zero on any drift (CI/regression gate)
"""
import argparse
import difflib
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

# Known regression checklist (targeted sanity check for key Osaka 1993 features, NOT a general swap detector).
# Use --snapshot / --compare [--strict] for general resolved-text drift detection across all references.
REGRESSION_CHECKLIST_REFS = {
    "mission_templates.txt": [
        # 1. Underground Arena (opening, forfeit, victory tiers, defeat)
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
        # Aniki ledger recovery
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
                    refs.append({"idx": idx, "key": f"<OOB #{idx}>", "text": f"<OOB #{idx}>"})
                else:
                    refs.append({"idx": idx, "key": qstrs[idx][0], "text": qstrs[idx][1]})
        per_file[fn] = refs
    return per_file, oob


def diff_text_sequences(old_texts, new_texts):
    """Align two resolved-text sequences via SequenceMatcher to avoid cascading index shifts."""
    sm = difflib.SequenceMatcher(None, old_texts, new_texts, autojunk=False)
    changes = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        if tag == "replace":
            # Pair up replacements 1:1, emit leftover as delete/insert
            common = min(i2 - i1, j2 - j1)
            for k in range(common):
                changes.append(("REPLACE", i1 + k, j1 + k, old_texts[i1 + k], new_texts[j1 + k]))
            for k in range(common, i2 - i1):
                changes.append(("DELETE", i1 + k, j1 + common, old_texts[i1 + k], None))
            for k in range(common, j2 - j1):
                changes.append(("INSERT", i1 + common, j1 + k, None, new_texts[j1 + k]))
        elif tag == "delete":
            for i in range(i1, i2):
                changes.append(("DELETE", i, j1, old_texts[i], None))
        elif tag == "insert":
            for j in range(j1, j2):
                changes.append(("INSERT", i1, j, None, new_texts[j]))
    return changes


def main():
    parser = argparse.ArgumentParser(description="Verify quick_strings.txt references across compiled *.txt files.")
    parser.add_argument("--repo", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    parser.add_argument("--snapshot", help="Write resolved reference snapshot to JSON file (standalone mode skips checklist)")
    parser.add_argument("--compare", help="Compare current resolved texts against a prior JSON snapshot")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero if --compare detects any resolved-text drift")
    parser.add_argument("--max-diff-lines", type=int, default=50, help="Max change items to print per file (0 = unlimited)")
    args = parser.parse_args()

    qstrs = load_quick_strings(args.repo)
    per_file, oob = extract_refs(args.repo, qstrs)

    # Pure snapshot mode: write JSON unconditionally (even if pre-build artifacts are broken) and exit 0
    if args.snapshot and not args.compare:
        snap = {fn: [r["text"] for r in refs] for fn, refs in per_file.items()}
        with open(args.snapshot, "w", encoding="utf-8") as f:
            json.dump(snap, f, ensure_ascii=False, indent=2)
        print(f"[verify_qstr_refs] Wrote snapshot ({sum(len(v) for v in snap.values())} refs) to {args.snapshot}")
        return

    cns = load_cns_qstrs(args.repo)
    errors = []
    if oob:
        for fn, idx in oob:
            errors.append(f"OUT-OF-BOUNDS qstr #{idx} in {fn} (max={len(qstrs)-1})")

    empty_entries = [(i, k) for i, (k, t) in enumerate(qstrs) if not t.strip()]
    for idx, key in empty_entries:
        errors.append(
            f"EMPTY quick_string #{idx} ({key!r}) in quick_strings.txt — Warband fscanf('%s %s') crashes with Unexpected EOF; use (str_clear, sN) instead of '@'"
        )

    total_refs = sum(len(v) for v in per_file.values())
    print(
        f"[verify_qstr_refs] quick_strings={len(qstrs)}, scanned_refs={total_refs}, "
        f"out_of_bounds={len(oob)}, empty_entries={len(empty_entries)}"
    )

    # Targeted regression checklist
    for fn, expected_keys in REGRESSION_CHECKLIST_REFS.items():
        found_keys = set(r["key"] for r in per_file.get(fn, []))
        for ek in expected_keys:
            if ek not in found_keys:
                errors.append(f"MISSING regression qstr ref {ek} in {fn}")
            if ek not in cns:
                errors.append(f"MISSING CNS translation for {ek} in languages/cns/quick_strings.csv")

    if args.snapshot:
        snap = {fn: [r["text"] for r in refs] for fn, refs in per_file.items()}
        with open(args.snapshot, "w", encoding="utf-8") as f:
            json.dump(snap, f, ensure_ascii=False, indent=2)
        print(f"[verify_qstr_refs] Wrote snapshot to {args.snapshot}")

    total_changes = 0
    drifted_files = 0
    if args.compare:
        with open(args.compare, "r", encoding="utf-8") as f:
            old_snap = json.load(f)
        for fn in sorted(set(old_snap.keys()) | set(per_file.keys())):
            old_texts = old_snap.get(fn, [])
            new_texts = [r["text"] for r in per_file.get(fn, [])]
            if old_texts == new_texts:
                continue
            drifted_files += 1
            changes = diff_text_sequences(old_texts, new_texts)
            total_changes += len(changes)
            print(f"[DIFF] {fn}: {len(changes)} change(s) (old_count={len(old_texts)}, new_count={len(new_texts)})")
            limit = len(changes) if args.max_diff_lines <= 0 else min(len(changes), args.max_diff_lines)
            for kind, oi, ni, a, b in changes[:limit]:
                if kind == "REPLACE":
                    print(f"  REPLACE old#{oi}->new#{ni}: OLD={a[:65]!r}  NEW={b[:65]!r}")
                elif kind == "DELETE":
                    print(f"  DELETE  old#{oi}: {a[:80]!r}")
                elif kind == "INSERT":
                    print(f"  INSERT  new#{ni}: {b[:80]!r}")
            if len(changes) > limit:
                print(f"  ... ({len(changes) - limit} more change(s) in {fn})")

        if total_changes == 0:
            print("[verify_qstr_refs] Snapshot comparison: 0 resolved-text drifts.")

    if errors:
        print("\n[FAIL] Quick-string verification errors:")
        for e in errors:
            print("  -", e)
        sys.exit(1)

    if total_changes > 0:
        if args.strict:
            print(
                f"\n[FAIL] --strict mode: {total_changes} resolved-text change(s) across {drifted_files} file(s)."
            )
            sys.exit(1)
        print(
            f"\n[DRIFT] {total_changes} resolved-text change(s) across {drifted_files} file(s) "
            f"(review changes above; re-run with --strict to fail on drift)."
        )
        return

    if args.compare:
        print("[PASS] All quick_strings bounds, regression checklist, CNS entries, and snapshot comparison clean.")
    else:
        print("[PASS] All quick_strings bounds, regression checklist, and CNS entries clean.")


if __name__ == "__main__":
    main()
