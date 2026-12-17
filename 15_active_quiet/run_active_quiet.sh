#!/bin/bash
# renders 15_active_quiet/15_active_quiet.qmd (after 7_merge)
cd "/mnt/filestorage/users/Martín Suárez Álvarez (marsua)/sc/KKIK_parse"
source init.sh >/dev/null

date; echo "== 15_active_quiet"
quarto render 15_active_quiet/15_active_quiet.qmd
echo "EXIT: $?"; date
