#!/bin/bash
# renders 12_genes/12_genes.qmd (after 7_merge)
cd "/mnt/filestorage/users/Martín Suárez Álvarez (marsua)/sc/KKIK_parse"
source init.sh >/dev/null

date; echo "== 12_genes"
quarto render 12_genes/12_genes.qmd
echo "EXIT: $?"; date
