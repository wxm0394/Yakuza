# -*- coding: utf-8 -*-
"""
Yakuza (Gang of Nishinariku) Modular Assembly & Verification Coordinator
========================================================================
Mirrors the SnS_remake modular architecture:
  - Stage 1: Standard Warband `module_*.py` entry points compiled via
             Python 3 W.R.E.C.K. (`compile.py` / `compiler.py`).
  - Stage 2: Yakuza domain logic housed cleanly inside `core/` and
             `systems/{economy,world,story,faction,localization}/`.
  - Stage 3: Domain-aware ModMerger resolution (preserving backward
             compatibility with top-level local plugins such as
             `yakuza_batch34_*.py`).
  - Stage 4: Automated 5-layer `core.validation` gate producing
             `build/reports/validation_report.json` with zero silent warnings.
"""

import pathlib

from core.validation import run_build_validations


def verify_and_assemble(ms_dir: pathlib.Path, build_mode: str = "") -> dict:
    # Verify core & domain packages import cleanly
    import core.shared_constants  # noqa: F401
    import core.global_variables  # noqa: F401
    import core.menu_util  # noqa: F401
    import systems.economy  # noqa: F401
    import systems.world  # noqa: F401
    import systems.story  # noqa: F401
    import systems.faction  # noqa: F401
    import systems.localization  # noqa: F401

    return run_build_validations(ms_dir, build_mode=build_mode)
