#!/bin/bash
# Full replay (hours).  Finished chunks in run/ are skipped when restarted.  JOBS = parallel processes.
set -e; cd "$(dirname "$0")/.."; J=${JOBS:-4}; L="python3 code/lib.py"; E=code/excl.sh; H=code/heavyrun.sh
gen(){ [ -s $6 ] || $L $1 $2 $3 $4 $5 $6 $J; }
gen 8 22 75 7 22 cat/col8.txt; gen 9 22 82 7 22 cat/col9.txt; gen 10 22 88 7 22 cat/col10.txt; gen 11 22 94 7 22 cat/col11.txt
gen 9 20 76 7 20 cat/row9.txt; gen 10 20 82 7 20 cat/row10.txt; gen 11 20 87 7 20 cat/row11.txt
python3 code/cliq.py cat/col11.txt 7; python3 code/cliq.py cat/row11.txt 7      # both must report 0
$E cat/col8.txt 8 22 13 8 22 208 $J col8;  $E cat/col9.txt 9 22 12 8 22 208 $J col9
$E cat/col10.txt 10 22 11 8 22 208 $J col10; $E cat/col11.txt 11 22 10 8 22 208 $J col11
$E cat/row9.txt 9 20 14 8 20 208 $J row9;  $E cat/row10.txt 10 20 13 8 20 208 $J row10; $E cat/row11.txt 11 20 12 8 20 208 $J row11
$E cat/row9.txt 9 20 13 8 20 201 $J s201_row9; $E cat/row10.txt 10 20 12 8 20 201 $J s201_row10; $E cat/row11.txt 11 20 11 8 20 201 $J s201_row11
gen 9 22 81 7 22 cat/col9_81.txt; gen 10 20 81 7 20 cat/row10_81.txt             # the first needs about 5 GB of memory
for t in "0 0 9 0 0" "0 1 7 1 0" "0 2 5 2 0"; do bin/pick 9 $t < cat/col9_81.txt > cat/col9_81_${t// /}.txt; done
for t in "0 9 1 0 0" "1 8 0 1 0"; do bin/pick 10 $t < cat/row10_81.txt > cat/row10_81_${t// /}.txt; done
$H cat/row10_81_09100.txt h_row_09100 $J 10 20 8 12 9 "2 9 2 0 0" "3 7 3 0 0" "4 5 4 0 0" "5 3 5 0 0" "3 8 1 1 0" "4 6 2 1 0"
$H cat/row10_81_18010.txt h_row_18010 $J 10 20 8 12 9 "2 9 2 0 0" "3 7 3 0 0" "2 10 0 1 0"
grep -h "^open" run/h_row_09100/*.out | sed 's/open //' > run/open.txt || true    # placed completely below; "open 0" is expected
for g in "2 9 2 0 0" "3 7 3 0 0" "4 5 4 0 0" "5 3 5 0 0" "3 8 1 1 0" "4 6 2 1 0"; do echo "[$g] $(bin/heavy 10 20 8 12 8 "$g" < run/open.txt | tail -1)"; done
$H cat/col9_81_00900.txt h_col_00900 $J 9 22 8 11 10 "1 1 9 1 0" "0 4 6 2 0" "0 4 7 0 1" "1 2 7 2 0" "0 5 4 3 0" "0 5 5 1 1" "1 3 5 3 0" "1 3 6 1 1" "2 1 6 3 0" "0 6 2 4 0" "0 6 3 2 1" "0 6 4 0 2" "1 4 3 4 0" "0 7 0 5 0"
$H cat/col9_81_01710.txt h_col_01710 $J 9 22 8 11 10 "0 3 8 1 0" "0 4 7 0 1" "0 5 5 1 1" "0 6 2 4 0" "1 1 9 1 0" "1 2 7 2 0" "1 2 8 0 1" "2 0 8 2 0"
$H cat/col9_81_02520.txt h_col_02520 $J 9 22 8 11 10 "0 3 8 1 0" "0 4 6 2 0" "0 5 4 3 0" "1 1 9 1 0" "1 2 7 2 0"
cd code; python3 profiles.py; python3 stage2.py; python3 stage3.py; python3 seven_exact.py 3 0
