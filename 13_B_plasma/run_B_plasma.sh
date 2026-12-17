#!/bin/bash
# renders 13_B_plasma/13_B_plasma.qmd (after 7_merge)
cd "/mnt/filestorage/users/Martín Suárez Álvarez (marsua)/sc/KKIK_parse"
source init.sh >/dev/null

date; echo "== 13_B_plasma"
quarto render 13_B_plasma/13_B_plasma.qmd
echo "EXIT: $?"; date
