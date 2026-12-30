# go.sh look|batch N... : start a GitHub run for these films
cd /home/claude/bongda; w=$1; shift; K=""
for n in "$@"; do n=$(printf %03d $((10#$n))); K="$K $(sed -n 's/^key //p' films/$n.txt)"; done; K=$(echo $K)
if [ $w = batch ]; then gh api -X POST repos/thuexemayhanoi/bongda/actions/workflows/batch.yml/dispatches -f ref=main -f "inputs[keys]=$K" -f 'inputs[together]=2'; else gh api -X POST repos/thuexemayhanoi/bongda/actions/workflows/look.yml/dispatches -f ref=main -f "inputs[keys]=$K"; fi; echo "$w: $K"
