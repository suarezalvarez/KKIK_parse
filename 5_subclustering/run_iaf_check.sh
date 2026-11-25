#!/bin/bash
# IL11/IL6/CXCL5 (IAF) check in the stromal compartment before and after round 2 removal
cd "/mnt/filestorage/users/Martín Suárez Álvarez (marsua)/sc/KKIK_parse"
source init.sh >/dev/null
date; echo "== iaf_check"
quarto render 5_subclustering/iaf_check.qmd
echo "EXIT: $?"; date
