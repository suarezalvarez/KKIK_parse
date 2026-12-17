#!/bin/bash
# renders 9_mcastra/9_mcastra_MSA_centred_immune_ct2.qmd
cd "/mnt/filestorage/users/Martín Suárez Álvarez (marsua)/sc/KKIK_parse"
source init.sh >/dev/null

date; echo "== 9_mcastra_MSA_centred_immune_ct2"
quarto render 9_mcastra/9_mcastra_MSA_centred_immune_ct2.qmd
echo "EXIT: $?"; date
