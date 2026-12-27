# Zarankiewicz number z(21,23;3,3) = 207 (computer search, conditional on cited lemmas)

**Result (2026-12-27).** Every 21 x 23 0/1 matrix with 208 ones contains an all-ones 3 x 3 submatrix, given the cited
results of J. Davies listed under "Inputs". Deleting two nine-rows from the known 225-one 23 x 23 matrix leaves 207 ones,
so z(21,23;3,3) = 207. Before this work the value was known to be 207 or 208.

This is a computer search that has not been reviewed by anyone else.
Calculations and the writing of this document used an AI Assistant.

## Inputs (cited, not re-run here)

All from J. Davies, github.com/jasondavies/zarankiewicz-numbers (last commit 2026-12-03), unless noted.

- z(21,23) is 207 or 208; z(21,22) = 201, z(21,21) = 193, z(20,23) <= 200, z(20,22) <= 193.
- Every 201-one 21 x 22 matrix has row minimum nine and at least three columns of degree eight.
- The other upper bounds in `code/ubounds.py` (field `CITED`); the entries for 13 x 14, 14 x 15 and 15 x 16 are from
  Collins, Riasanovsky, Wallace and Radziszowski. The table is closed under averaging over deleted lines.

## Setting

Suppose a 21 x 23 matrix has 208 ones and no all-ones 3 x 3. Deleting a line gives: every row has degree at least 8,
every column has degree at least 7, and at most one column has degree 7 (two would leave 194 > 193).

- Two rows share at most six columns. Seven would need at least 55 ones, but the two rows give 14 and the other 19 rows at most 38.
- Two columns share at most six rows, except that they can share seven rows when all seven have degree 8
  (56 ones needed, 14 + 42 available).

The *load* of a row is the sum of (column degree - 1) over its columns, and the load of a column is the sum of
(row degree - 1) over its rows. Fix a line of degree p (the mark). The other parallel lines restrict to blocks on its p points;
two blocks meet in at most two points, and the total block size is the load.

## Step 1: load bounds

For each row of the table, all block families with that load or more are listed up to relabelling, with every
point in at least 7 blocks, and every family is tested for completion to the full matrix. None completes.

| Marked line | Points, blocks | Load tested | Families | Bound obtained |
|---|---|---:|---:|---|
| column of degree 8 | 8, 22 | >= 75 | 530,804 | load <= 74 |
| column of degree 9 | 9, 22 | >= 82 | 85,350 | load <= 81 |
| column of degree 10 | 10, 22 | >= 88 | 966,652 | load <= 87 |
| 11 rows of a column | 11, 22 | >= 94 | 13,786 | load <= 93 |
| row of degree 9 | 9, 20 | >= 76 | 9,988 | load <= 75 |
| row of degree 10 | 10, 20 | >= 82 | 2,019 | load <= 81 |
| 11 columns of a row | 11, 20 | >= 87 | 188 | load <= 86 |

The three row searches are run twice: at weight 208 on 21 x 23, and at weight 201 on 21 x 22 for the matrix left after
deleting a column of degree 7. For eleven marked points on a longer line, a further line through the mark would need seven
blocks meeting pairwise in at most one point; no family in either 11-point list has seven such blocks.

Blocks of size six are included (`code/six.py`). A block of size seven (two columns on seven rows of degree 8) is not
listed. It cannot break the bounds for degrees 8, 9 and 10. At degree 8 the last row would need degree 27. At degree 9 the
last two rows would have degree sum at least 35, but two rows have degree sum at most 29. At degree 10 the last three rows
would have degree sum at least 42 and cover at least 42 - 18 = 24 columns. For longer columns containing seven or more rows
of degree 8, step 2 uses no bound.

## Step 2: degree sequences, all columns of degree at least 8

There are 2,558 row and 554 column degree sequences that pass the deletion bounds (every set of lowest lines can be deleted
without exceeding the table). Counting pairs of ones, the sum over rows of the degrees of their columns equals the sum
of the squared column degrees, and the same holds after transposing. Bounding each row and column by step 1 leaves
**118 pairs** of sequences, with all degrees between 8 and 12.

For each pair, let the unknowns count the rows and columns of each type, where the type of a line says how many crossing
lines of each degree it meets. The constraints are the incidence counts, at most two common positions for three lines and at most
six for two lines. For 72 pairs this integer system has no solution. For the other 46 it has none once
five marked-line types are removed:

| Marked line | Degrees of the crossing lines | Families | Completions |
|---|---|---:|---:|
| column of degree 9, load 81 | nine 10 | 11,648 | 0 |
| column of degree 9, load 81 | one 9, seven 10, one 11 | 430,610 | 0 |
| column of degree 9, load 81 | two 9, five 10, two 11 | 2,379,359 | 0 |
| row of degree 10, load 81 | nine 9, one 10 | 5,487 | 0 |
| row of degree 10, load 81 | one 8, eight 9, one 11 | 5,197 | 0 |

Here the degrees of the missing lines are known exactly from the pair of sequences, and each type is searched only for the
multisets it is used with (`BANS` in `code/stage3.py`). Eight families of the fourth type passed the first test, which
places only the missing lines of degree nine or more; placing all missing lines excluded them (`logs/open8.txt`, `logs/h8.txt`).

## Step 3: one column of degree 7

Delete it. The remaining 21 x 22 matrix has 201 ones, so by the cited results its rows have degree at least nine and at least
three of its columns have degree eight. The same count, with rows split by whether they meet the deleted column, leaves 36
pairs of sequences, and none has a solution. No marked-line type has to be removed here.

The integer systems in steps 2 and 3 are refuted in exact integer arithmetic: linear programming proposes multipliers, and the
script checks the resulting contradiction with integers, branching where needed (at most 7 nodes); see `logs/step2.txt` and `logs/step3.txt`.

## Checks

- Known matrices: for the 207-one and 201-one matrices, every marked line that the programs finished was reported as completable. No
  completable line was excluded (`code/control.py`, `logs/control.txt`).
- The two completion programs (`borders` and `heavy`) agree on 3,500 random small cases, both completable and not (`code/diff.py`).
- A second generator, which adds blocks one at a time, gives the same families as the main one for the lists marked in `logs/generators.txt`.
- For the four longest lists (8, 9 and 10 points with 22 blocks, 10 points with 20), random block replacements starting from
  members reached between 164,211 and 564,225 different admissible families each, and none was missing from its list (`code/walk.cpp`, `logs/walk.txt`).
- The type counts of seven known matrices satisfy every constraint of the integer systems (`code/control_system.py`, `logs/control_system.txt`).
- The canonical form gives equal results on 200,000 randomly relabelled families.

## Caveats

- The result depends on the cited results above, which were not replayed here.
- The search is a replayable computation, not a certificate. The step 2 and step 3 refutations are checked exactly, but the
  exclusion of the marked lines rests on the C++ programs.
- `borders` and the two generators are Davies' programs with small changes, so they are not independent of his work.

## Files and replay

- `code/setup.sh DIR`: takes `small_points.cpp`, `ten_points.cpp` and `borders.cpp` from a clone of Davies' repository in DIR, applies the
  changes and compiles. The canonical form (`canon.hpp`) replaces nauty. An AVX-512 processor with VPOPCNTDQ is needed.
- `code/run_all.sh`: lists, exclusions and step 2 and 3 checks. The exclusions take several hours on four cores.
- `logs/`: counts per list, the exact-check output and the control runs.
