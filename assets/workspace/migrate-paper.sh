#!/usr/bin/env bash
set -euo pipefail
paper_root="$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
paper_python="${WORD_TO_LATEX_PYTHON:-$HOME/.local/share/word-to-latex/venv/bin/python}"
if [[ ! -x "$paper_python" ]]; then
  paper_python="$(command -v python3)"
fi
for paper_bin in "$HOME"/.TinyTeX/bin/*; do
  if [[ -d "$paper_bin" ]]; then
    export PATH="$paper_bin:$PATH"
  fi
done
if [[ -d "$paper_root/runtime" ]]; then
  export TEXINPUTS="$paper_root/runtime//:${TEXINPUTS:-}"
fi
cd -- "$paper_root"
exec "$paper_python" "$paper_root/scripts/run_pipeline.py" "$@"
