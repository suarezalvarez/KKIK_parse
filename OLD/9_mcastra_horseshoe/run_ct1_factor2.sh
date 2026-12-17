#!/bin/bash
# renders 9_mcastra/9_mcastra_ct1_factor2.qmd (after run_mcastra_mofa_approaches.sh)
cd "/mnt/filestorage/users/Martín Suárez Álvarez (marsua)/sc/KKIK_parse"
source init.sh >/dev/null

date; echo "== 9_mcastra_ct1_factor2"
quarto render 9_mcastra/9_mcastra_ct1_factor2.qmd
echo "EXIT: $?"; date
