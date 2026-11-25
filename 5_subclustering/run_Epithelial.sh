#!/bin/bash
# re-processes Epithelial after removing low-quality first-pass clusters (5_subclustering)
cd "/mnt/filestorage/users/Martín Suárez Álvarez (marsua)/sc/KKIK_parse"
source init.sh >/dev/null
date; echo "== 5_subclustering Epithelial"
quarto render 5_subclustering/5_subclustering.qmd -P compartment:Epithelial &&
    mv 5_subclustering/5_subclustering.html 5_subclustering/5_subclustering_Epithelial.html
echo "EXIT: $?"; date
