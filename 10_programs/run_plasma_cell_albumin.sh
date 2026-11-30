#!/bin/bash
# renders 10_programs/10_plasma_cell_albumin.qmd (after 7_merge)
cd "/mnt/filestorage/users/Martín Suárez Álvarez (marsua)/sc/KKIK_parse"
source init.sh >/dev/null

date; echo "== 10_plasma_cell_albumin"
quarto render 10_programs/10_plasma_cell_albumin.qmd
echo "EXIT: $?"; date
