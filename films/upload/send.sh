#!/bin/bash
# send.sh SAVED_RESULT : quiet transfer, prints the upload id when it is through
bash /home/claude/yt/go.sh "$1" > /tmp/go.txt 2>&1; grep -q "Transfer finished" /tmp/go.txt && head -1 /tmp/go.txt || tail -c 300 /tmp/go.txt
