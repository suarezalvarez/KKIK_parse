#!/bin/bash
# renders 9_mcastra/9_mcastra_mofa_approaches.qmd for four approaches in parallel (after 7_merge);
# each from its own copy, so that quarto's intermediate files do not collide
cd "/mnt/filestorage/users/Martín Suárez Álvarez (marsua)/sc/KKIK_parse"
source init.sh >/dev/null

run() {  # name level compartment centre
    f=9_mcastra/9_mcastra_mofa_$1.qmd
    cp 9_mcastra/9_mcastra_mofa_approaches.qmd "$f"
    quarto render "$f" -P name:$1 -P level:$2 -P compartment:$3 -P centre:$4 > 9_mcastra/nh_mofa_$1.log 2>&1
    echo "$1 EXIT: $?"
    rm -f "$f"
}

date
run ct1 cell_type_1 all false &
run ct1_centred cell_type_1 all true &
run immune_ct2 cell_type_2 Immune false &
run ct2 cell_type_2 all false &
wait
echo "EXIT: done"; date
