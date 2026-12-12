# Data licenses

The training pipeline clones these repositories at build time. No third-party source code is committed to this repository.

| Repository | License | Role |
|---|---|---|
| [TheAlgorithms/C-Plus-Plus](https://github.com/TheAlgorithms/C-Plus-Plus) | MIT | pilot |
| [kth-competitive-programming/kactl](https://github.com/kth-competitive-programming/kactl) | CC0-1.0 | pilot |
| [ShahjalalShohag/code-library](https://github.com/ShahjalalShohag/code-library) | MIT | next run |
| [bqi343/cp-notebook](https://github.com/bqi343/cp-notebook) | CC0-1.0 | next run |
| [ecnerwala/cp-book](https://github.com/ecnerwala/cp-book) | CC0-1.0 | next run |
| [NyaanNyaan/library](https://github.com/NyaanNyaan/library) | CC0-1.0 | next run |

The pilot numbers in the README and model card come from the first two repositories only. Run `scripts/download_data.sh` and `scripts/prepare_data.py` to build the next dataset.

Before redistributing weights or datasets, re-check each upstream license and its attribution requirements. This file is a record, not legal advice.
