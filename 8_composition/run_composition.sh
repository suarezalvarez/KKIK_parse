#!/bin/bash
# waits for 7_merge, then renders 8_composition
cd "/mnt/filestorage/users/Martín Suárez Álvarez (marsua)/sc/KKIK_parse"
source init.sh >/dev/null


date; echo "== 8_composition"
quarto render 8_composition/8_composition.qmd
echo "EXIT: $?"; date
