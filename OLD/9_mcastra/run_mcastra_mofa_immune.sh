#!/bin/bash
# renders 9_mcastra/9_mcastra_mofa_immune.qmd (after 7_merge)
cd "/mnt/filestorage/users/Martín Suárez Álvarez (marsua)/sc/KKIK_parse"
source init.sh >/dev/null

date; echo "== 9_mcastra_mofa_immune"
quarto render 9_mcastra/9_mcastra_mofa_immune.qmd
echo "EXIT: $?"; date
