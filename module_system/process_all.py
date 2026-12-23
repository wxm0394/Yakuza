#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Yakuza (Gang of Nishinariku) Single-Process Python 3 Build & Validation Entry Point
===================================================================================
Usage:
  python3 -B module_system/process_all.py
  YAKUZA_BUILD_MODE=source-only python3 -B module_system/process_all.py
"""

import os
import pathlib
import runpy
import sys
import time

MS_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(MS_DIR))
os.chdir(str(MS_DIR))


def main() -> None:
    t0 = time.perf_counter()
    # Stage 1-3: Run Python 3 W.R.E.C.K. compiler
    ns = runpy.run_path(str(MS_DIR / "compile.py"), run_name="__main__")
    wreck = ns.get("WRECK")
    if wreck is not None and ((not wreck.successful) or wreck.errors):
        sys.exit(1)

    # Stage 4: Run 5-layer static, semantic, localization & asset validation
    from assembly.compile_modules import verify_and_assemble
    verify_and_assemble(MS_DIR)

    dt = time.perf_counter() - t0
    print(f"=== Yakuza Single-Process Python 3 Build & 5-Layer Validation Complete in {dt:.2f}s ===")


if __name__ == "__main__":
    main()
