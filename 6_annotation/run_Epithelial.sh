#!/bin/bash
# annotates Epithelial (6_annotation)
cd "/mnt/filestorage/users/Martín Suárez Álvarez (marsua)/sc/KKIK_parse"
source init.sh >/dev/null
date; echo "== 6_annotation Epithelial"
quarto render 6_annotation/6_annotation.qmd -P compartment:Epithelial &&
    mv 6_annotation/6_annotation.html 6_annotation/6_annotation_Epithelial.html
echo "EXIT: $?"; date
