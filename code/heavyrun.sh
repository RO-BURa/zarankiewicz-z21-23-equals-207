#!/bin/bash
# heavyrun.sh catalogue tag jobs points n cmin cmax H goals... ; resumable
cat=$1 tag=$2 j=$3; shift 3; d=$PWD/run/$tag; mkdir -p $d
[ -f $d/list ] || { N=$(wc -l < $cat); L=$(( N/800+1 )); shuf --random-source=<(yes) $cat | split -l $L -a 3 - $d/c_; ls $d/c_* > $d/list; printf '%q ' "$@" > $d/args; }
export HARGS="$(cat $d/args)"
xargs -a $d/list -P $j -I{} bash -c '[ -s {}.out ] || { eval "bin/heavy $HARGS" < {} > {}.tmp && mv {}.tmp {}.out; }'
echo "$tag: catalogue $(wc -l < $cat) $(cat $d/*.out | awk '/^processed/{s+=$2;o+=$4} END{print "processed",s+0,"open",o+0}') chunks $(ls $d/*.out | wc -l)/$(wc -l < $d/list)"
