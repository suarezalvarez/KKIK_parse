#!/bin/bash
# renders 11_modules/11_modules.qmd (after 7_merge)
cd "/mnt/filestorage/users/Martín Suárez Álvarez (marsua)/sc/KKIK_parse"
source init.sh >/dev/null

date; echo "== 11_modules"
quarto render 11_modules/11_modules.qmd
echo "EXIT: $?"; date
