#!/bin/bash
set -euo pipefail

ROOT="${RIVERGPT_WS:-$(cd "$(dirname "$0")/.." && pwd)}"
mkdir -p "$ROOT/repos" "$ROOT/repos_solutions"

clone_into() {
  local url="$1" name="$2" parent="$3"
  if [ -d "$parent/$name" ]; then
    echo "exists: $parent/$name"
  else
    git clone --depth 1 "$url" "$parent/$name"
  fi
}

clone_into https://github.com/TheAlgorithms/C-Plus-Plus.git TheAlgorithms-C-Plus-Plus "$ROOT/repos"
clone_into https://github.com/kth-competitive-programming/kactl.git kactl "$ROOT/repos"
clone_into https://github.com/ShahjalalShohag/code-library.git code-library "$ROOT/repos"
clone_into https://github.com/bqi343/cp-notebook.git cp-notebook "$ROOT/repos"
clone_into https://github.com/ecnerwala/cp-book.git cp-book "$ROOT/repos"
clone_into https://github.com/NyaanNyaan/library.git library "$ROOT/repos"

clone_into https://github.com/omonimus1/competitive-programming.git omonimus1-competitive-programming "$ROOT/repos_solutions"
clone_into https://github.com/afrozchakure/Competitive-Programming-Solutions.git afrozchakure-Competitive-Programming-Solutions "$ROOT/repos_solutions"
clone_into https://github.com/SH-anonta/Competitive-Programming-Solutions.git SH-anonta-Competitive-Programming-Solutions "$ROOT/repos_solutions"
clone_into https://github.com/ks-iitjmu/MyCSES.git ks-iitjmu-MyCSES "$ROOT/repos_solutions"
clone_into https://github.com/sobhanbera/algorithms.git sobhanbera-algorithms "$ROOT/repos_solutions"
clone_into https://github.com/Manwe56/competitive-programming.git Manwe56-competitive-programming "$ROOT/repos_solutions"
clone_into https://github.com/deveshsangwan/Coding-Ninjas-Competitive-Programming.git deveshsangwan-Coding-Ninjas-Competitive-Programming "$ROOT/repos_solutions"
clone_into https://github.com/derekxu16/competitive-programming-solutions.git derekxu16-competitive-programming-solutions "$ROOT/repos_solutions"
