#!/bin/bash
# re-processes Stromal after removing low-quality, contamination and doublet clusters in two rounds (5_subclustering)
cd "/mnt/filestorage/users/Martín Suárez Álvarez (marsua)/sc/KKIK_parse"
source init.sh >/dev/null
date; echo "== 5_subclustering Stromal"
quarto render 5_subclustering/5_subclustering.qmd -P compartment:Stromal &&
    mv 5_subclustering/5_subclustering.html 5_subclustering/5_subclustering_Stromal.html
echo "EXIT: $?"; date
