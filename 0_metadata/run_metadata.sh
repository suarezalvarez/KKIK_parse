#!/bin/bash
# renders 0_metadata/0_metadata.qmd
cd "/mnt/filestorage/users/Martín Suárez Álvarez (marsua)/sc/KKIK_parse"
source init.sh >/dev/null

date; echo "== 0_metadata"
quarto render 0_metadata/0_metadata.qmd
echo "EXIT: $?"; date
