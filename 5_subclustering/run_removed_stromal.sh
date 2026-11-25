#!/bin/bash
# re-clusters the stromal cells removed in round 1 and checks for recoverable annotated programs
cd "/mnt/filestorage/users/Martín Suárez Álvarez (marsua)/sc/KKIK_parse"
source init.sh >/dev/null
date; echo "== removed_stromal"
quarto render 5_subclustering/removed_stromal.qmd
echo "EXIT: $?"; date
