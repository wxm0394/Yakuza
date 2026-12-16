#!/usr/bin/env bash
set -euo pipefail

# Warband Module System / W.R.E.C.K. requires Python 2.7 (PyPy2 or CPython 2.7).
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

PY2_BIN=""
for cand in "${PY2:-}" /tmp/pypy2/bin/pypy pypy pypy2 python2 python2.7 python; do
    [ -z "$cand" ] && continue
    if command -v "$cand" >/dev/null 2>&1; then
        if "$cand" -c 'import sys; sys.exit(0 if sys.version_info[0] == 2 else 1)' 2>/dev/null; then
            PY2_BIN="$cand"
            break
        fi
    fi
done

if [ -z "$PY2_BIN" ]; then
    echo "ERROR: Python 2.7 (pypy2 or python2) is required to compile Warband module_system." >&2
    echo "Hint: install pypy2.7 or python2, or pass PY2=/path/to/pypy ./build_module.sh" >&2
    exit 1
fi

echo "Using Python 2 interpreter: $PY2_BIN ($("$PY2_BIN" --version 2>&1 | head -n 1))"
"$PY2_BIN" compile.py
rm -f *.pyc
if command -v python3 >/dev/null 2>&1 && [ -f "../tools/verify_qstr_refs.py" ]; then
    python3 ../tools/verify_qstr_refs.py
fi
echo
echo "______________________________"
echo "Module compilation finished."
