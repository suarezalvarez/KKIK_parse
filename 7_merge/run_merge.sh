#!/bin/bash
# merges the annotated compartments (7_merge)
cd "/mnt/filestorage/users/Martín Suárez Álvarez (marsua)/sc/KKIK_parse"
source init.sh >/dev/null
date; echo "== 7_merge"
quarto render 7_merge/7_merge.qmd
echo "EXIT: $?"; date
