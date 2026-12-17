#!/bin/bash
# renders 10_programs/10_progeny_cell_plots.qmd (after 10_progeny_cells)
cd "/mnt/filestorage/users/Martín Suárez Álvarez (marsua)/sc/KKIK_parse"
source init.sh >/dev/null

date; echo "== 10_progeny_cell_plots"
quarto render 10_programs/10_progeny_cell_plots.qmd
echo "EXIT: $?"; date
