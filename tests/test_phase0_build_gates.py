"""Phase 0 build-gate regression tests:
1. compile.py / process_all.py must exit non-zero on any compilation error.
2. verify_qstr_refs.py --strict allows pure INSERT (still prints), fails on REPLACE/DELETE,
   and requires newly added quick_strings to have both JA and CNS translations.
3. Layer 4 catches map icon IDs > 255 referenced in parties / party_templates source.
"""
import os
import pathlib
import shutil
import subprocess
import sys

MOD_ROOT = pathlib.Path(__file__).resolve().parent.parent
MS_DIR = MOD_ROOT / "module_system"
VERIFY_SCRIPT = MOD_ROOT / "tools" / "verify_qstr_refs.py"

if str(MS_DIR) not in sys.path:
    sys.path.insert(0, str(MS_DIR))

from core.validation import _check_source_map_icon_ids  # noqa: E402

TAG_QUICK_STRING = 22
QSTR_BASE = TAG_QUICK_STRING << 56


def _qstr_tok(idx: int) -> str:
    return str(QSTR_BASE | idx)


def _make_synthetic_qstr_repo(root: pathlib.Path, qstrs, script_indices, ja_map, cns_map):
    (root / "languages" / "ja").mkdir(parents=True, exist_ok=True)
    (root / "languages" / "cns").mkdir(parents=True, exist_ok=True)
    q_lines = [str(len(qstrs))] + [f"{k} {v}" for k, v in qstrs]
    (root / "quick_strings.txt").write_text("\n".join(q_lines) + "\n", encoding="utf-8")
    (root / "scripts.txt").write_text(" ".join(_qstr_tok(i) for i in script_indices) + "\n", encoding="utf-8")
    (root / "languages" / "ja" / "quick_strings.csv").write_text(
        "\n".join(f"{k}|{v}" for k, v in ja_map.items()) + "\n", encoding="utf-8"
    )
    (root / "languages" / "cns" / "quick_strings.csv").write_text(
        "\n".join(f"{k}|{v}" for k, v in cns_map.items()) + "\n", encoding="utf-8"
    )


def test_process_all_exits_nonzero_on_compile_error(tmp_path):
    """Intentionally broken module_scripts.py must make process_all.py exit non-zero."""
    tmp_ms = tmp_path / "module_system"
    tmp_ms.mkdir()
    tmp_out = tmp_path / "out"
    tmp_out.mkdir()

    # Symlink everything in module_system except module_info.py and module_scripts.py
    for item in MS_DIR.iterdir():
        if item.name in ("module_info.py", "module_scripts.py", "process_all.py", "__pycache__"):
            continue
        os.symlink(item, tmp_ms / item.name)

    shutil.copy2(MS_DIR / "process_all.py", tmp_ms / "process_all.py")
    (tmp_ms / "module_info.py").write_text(
        f'export_dir = "{tmp_out.as_posix()}/"\n', encoding="utf-8"
    )
    # Deliberate compile error: undeclared identifier in a script
    (tmp_ms / "module_scripts.py").write_text(
        "from header_operations import *\n"
        "scripts = [\n"
        '  ("phase0_intentional_error_test", [(call_script, "script_definitely_does_not_exist_99999")]),\n'
        "]\n",
        encoding="utf-8",
    )

    env = os.environ.copy()
    env["YAKUZA_BUILD_MODE"] = "source-only"
    res = subprocess.run(
        [sys.executable, "-B", str(tmp_ms / "process_all.py")],
        cwd=str(tmp_ms),
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )
    combined = res.stdout + "\n" + res.stderr
    assert res.returncode != 0, f"Expected non-zero exit code on compile error, got 0.\n{combined}"
    assert "COMPILATION FAILED" in combined or "ERROR" in combined


def test_verify_qstr_refs_strict_insert_vs_replace_delete_and_bilingual(tmp_path):
    """--strict allows pure INSERT when JA+CNS exist, fails on missing JA/CNS, REPLACE, or DELETE."""
    base_q = [("qstr_hello", "Hello_world"), ("qstr_bye", "Goodbye_world")]
    base_ja = {"qstr_hello": "こんにちは", "qstr_bye": "さようなら"}
    base_cns = {"qstr_hello": "你好", "qstr_bye": "再见"}
    _make_synthetic_qstr_repo(tmp_path, base_q, [0, 1], base_ja, base_cns)

    snap = tmp_path / "snap.json"
    r0 = subprocess.run(
        [sys.executable, str(VERIFY_SCRIPT), "--repo", str(tmp_path), "--snapshot", str(snap)],
        capture_output=True, text=True,
    )
    assert r0.returncode == 0, r0.stdout + r0.stderr

    # 1) Pure INSERT with both JA & CNS -> PASS (exit 0) and still prints INSERT
    ins_q = base_q + [("qstr_new_ic", "New_IC_Ramp")]
    ins_ja = {**base_ja, "qstr_new_ic": "新ICランプ"}
    ins_cns = {**base_cns, "qstr_new_ic": "新高速匝道"}
    _make_synthetic_qstr_repo(tmp_path, ins_q, [0, 1, 2], ins_ja, ins_cns)
    r1 = subprocess.run(
        [sys.executable, str(VERIFY_SCRIPT), "--repo", str(tmp_path), "--compare", str(snap), "--strict", "--skip-checklist"],
        capture_output=True, text=True,
    )
    assert r1.returncode == 0, f"Pure INSERT with JA+CNS should pass:\n{r1.stdout}\n{r1.stderr}"
    assert "INSERT" in r1.stdout

    # 2) Pure INSERT missing JA -> FAIL (exit 1)
    _make_synthetic_qstr_repo(tmp_path, ins_q, [0, 1, 2], base_ja, ins_cns)
    r2 = subprocess.run(
        [sys.executable, str(VERIFY_SCRIPT), "--repo", str(tmp_path), "--compare", str(snap), "--strict", "--skip-checklist"],
        capture_output=True, text=True,
    )
    assert r2.returncode != 0
    assert "MISSING JA" in r2.stdout

    # 3) Pure INSERT missing CNS -> FAIL (exit 1)
    _make_synthetic_qstr_repo(tmp_path, ins_q, [0, 1, 2], ins_ja, base_cns)
    r3 = subprocess.run(
        [sys.executable, str(VERIFY_SCRIPT), "--repo", str(tmp_path), "--compare", str(snap), "--strict", "--skip-checklist"],
        capture_output=True, text=True,
    )
    assert r3.returncode != 0
    assert "MISSING CNS" in r3.stdout

    # 4) REPLACE existing resolved text -> FAIL (exit 1)
    rep_q = [("qstr_hello", "Changed_text"), ("qstr_bye", "Goodbye_world")]
    _make_synthetic_qstr_repo(tmp_path, rep_q, [0, 1], base_ja, base_cns)
    r4 = subprocess.run(
        [sys.executable, str(VERIFY_SCRIPT), "--repo", str(tmp_path), "--compare", str(snap), "--strict", "--skip-checklist"],
        capture_output=True, text=True,
    )
    assert r4.returncode != 0
    assert "REPLACE" in r4.stdout

    # 5) DELETE existing resolved text -> FAIL (exit 1)
    _make_synthetic_qstr_repo(tmp_path, base_q, [0], base_ja, base_cns)
    r5 = subprocess.run(
        [sys.executable, str(VERIFY_SCRIPT), "--repo", str(tmp_path), "--compare", str(snap), "--strict", "--skip-checklist"],
        capture_output=True, text=True,
    )
    assert r5.returncode != 0
    assert "DELETE" in r5.stdout


def test_layer4_catches_map_icon_id_over_255_in_parties_and_templates(tmp_path):
    """Layer 4 source check must flag icon_* references > 255 in parties and party_templates."""
    (tmp_path / "ID_map_icons.py").write_text(
        "icon_ship = 20\nicon_police_men = 256\nicon_army_force = 257\n",
        encoding="utf-8",
    )
    (tmp_path / "module_parties.py").write_text(
        'parties = [("ok", "OK", icon_ship, 0, 0, 0, 0, 0, 0, (0, 0), []),\n'
        '           ("bad", "Bad", icon_police_men | 0x400, 0, 0, 0, 0, 0, 0, (0, 0), [])]\n',
        encoding="utf-8",
    )
    (tmp_path / "module_party_templates.py").write_text(
        'party_templates = [("pt_bad", "Bad", icon_army_force, 0, 0, 0, [])]\n',
        encoding="utf-8",
    )

    errors = []
    _check_source_map_icon_ids(tmp_path, errors)
    assert len(errors) == 2, f"Expected 2 errors, got: {errors}"
    assert any("icon_police_men" in e and "256" in e for e in errors)
    assert any("icon_army_force" in e and "257" in e for e in errors)
