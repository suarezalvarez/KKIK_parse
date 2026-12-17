#!/bin/bash
# renders 14_taurus_geps/14_taurus_geps.qmd (after 7_merge and 13_B_plasma)
cd "/mnt/filestorage/users/Martín Suárez Álvarez (marsua)/sc/KKIK_parse"
source init.sh >/dev/null

date; echo "== 14_taurus_geps"
quarto render 14_taurus_geps/14_taurus_geps.qmd
echo "EXIT: $?"; date
