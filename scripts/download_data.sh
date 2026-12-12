#!/bin/bash
set -euo pipefail

ROOT="${RIVERGPT_WS:-$(cd "$(dirname "$0")/.." && pwd)}"
mkdir -p "$ROOT/repos"

clone() {
  local url="$1" name="$2"
  if [ -d "$ROOT/repos/$name" ]; then
    echo "exists: $name"
  else
    git clone --depth 1 "$url" "$ROOT/repos/$name"
  fi
}

clone https://github.com/TheAlgorithms/C-Plus-Plus.git TheAlgorithms-C-Plus-Plus
clone https://github.com/kth-competitive-programming/kactl.git kactl
clone https://github.com/ShahjalalShohag/code-library.git code-library
clone https://github.com/bqi343/cp-notebook.git cp-notebook
clone https://github.com/ecnerwala/cp-book.git cp-book
clone https://github.com/NyaanNyaan/library.git library
