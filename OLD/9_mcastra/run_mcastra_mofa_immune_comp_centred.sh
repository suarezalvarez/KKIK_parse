#!/bin/bash
# renders 9_mcastra/9_mcastra_mofa_immune_comp_centred.qmd (after 7_merge)
cd "/mnt/filestorage/users/Martín Suárez Álvarez (marsua)/sc/KKIK_parse"
source init.sh >/dev/null

date; echo "== 9_mcastra_mofa_immune_comp_centred"
quarto render 9_mcastra/9_mcastra_mofa_immune_comp_centred.qmd
echo "EXIT: $?"; date
