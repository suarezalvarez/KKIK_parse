#!/bin/bash
# renders 9_mcastra/9_mcastra_mofa_immune_comp_k.qmd (after 7_merge)
cd "/mnt/filestorage/users/Martín Suárez Álvarez (marsua)/sc/KKIK_parse"
source init.sh >/dev/null

date; echo "== 9_mcastra_mofa_immune_comp_k"
quarto render 9_mcastra/9_mcastra_mofa_immune_comp_k.qmd
echo "EXIT: $?"; date
