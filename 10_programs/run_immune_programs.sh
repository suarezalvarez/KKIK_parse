#!/bin/bash
# renders 10_programs/10_immune_programs.qmd (after 7_merge)
cd "/mnt/filestorage/users/Martín Suárez Álvarez (marsua)/sc/KKIK_parse"
source init.sh >/dev/null

date; echo "== 10_immune_programs"
quarto render 10_programs/10_immune_programs.qmd
echo "EXIT: $?"; date
