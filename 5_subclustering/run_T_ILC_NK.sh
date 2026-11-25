#!/bin/bash
# waits for the running immune render, then annotates Immune (6_annotation, saves T_ILC_NK subset)
# and re-processes T_ILC_NK (5_subclustering)
set -e
cd "/mnt/filestorage/users/Martín Suárez Álvarez (marsua)/sc/KKIK_parse"
source init.sh >/dev/null
while kill -0 260935 2>/dev/null; do sleep 30; done
grep -q "EXIT: 0" 5_subclustering/nh_Immune.out
date; echo "== 6_annotation Immune"
quarto render 6_annotation/6_annotation.qmd -P compartment:Immune
mv 6_annotation/6_annotation.html 6_annotation/6_annotation_Immune.html
date; echo "== 5_subclustering T_ILC_NK"
quarto render 5_subclustering/5_subclustering.qmd -P compartment:T_ILC_NK
mv 5_subclustering/5_subclustering.html 5_subclustering/5_subclustering_T_ILC_NK.html
date; echo "ALL DONE"
