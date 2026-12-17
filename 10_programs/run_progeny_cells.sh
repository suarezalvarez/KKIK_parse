#!/bin/bash
# renders 10_programs/10_progeny_cells.qmd (after 7_merge)
cd "/mnt/filestorage/users/Martín Suárez Álvarez (marsua)/sc/KKIK_parse"
source init.sh >/dev/null

date; echo "== 10_progeny_cells"
quarto render 10_programs/10_progeny_cells.qmd
echo "EXIT: $?"; date
