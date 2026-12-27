#!/bin/bash
# excl.sh catalogue p n extra lo hi w jobs tag : split and exclude everything, resumable per chunk; log lines "excluded N"
cat=$1 p=$2 n=$3 e=$4 lo=$5 hi=$6 w=$7 j=$8 tag=$9; d=$PWD/run/$tag; mkdir -p $d
[ -f $d/list ] || { N=$(wc -l < $cat); L=$(( N/400+1 )); shuf --random-source=<(yes) $cat | split -l $L -a 3 - $d/c_; ls $d/c_* > $d/list; }
xargs -a $d/list -P $j -I{} sh -c "[ -s {}.out ] || { bin/borders inside $p $n $e $lo $hi $w --gain < {} > {}.tmp && mv {}.tmp {}.out; }"
echo "$tag: catalogue $(wc -l < $cat), $(cat $d/*.out | awk '/^excluded/{s+=$2} /completion/{c++} END{print "excluded",s+0,"completions",c+0}')"
