#!/bin/bash
# setup.sh DIR : DIR is a clone of github.com/jasondavies/zarankiewicz-numbers (commit 7c38abb was used)
set -e; D=$(cd "$1"; pwd); cd "$(dirname "$0")/.."; mkdir -p bin cat run logs
for f in z18x19-k33/small_points z18-k33/ten_points; do sed 's#"../z16x18-k33/block_families.hpp"#"canon.hpp"#' $D/$f.cpp > code/$(basename $f).cpp; done
python3 code/patch_borders.py $D/z16x18-k33/borders.cpp code/borders.cpp
for f in small_points ten_points borders fam56 heavy heavyd pick canon_test walk; do g++ -std=c++20 -O3 -march=native code/$f.cpp -o bin/$f; done
bin/canon_test; echo "export ZDAVIES=$D" > bin/env
