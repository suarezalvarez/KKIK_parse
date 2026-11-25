#!/bin/bash
# stromal re-annotation (6_annotation), then merge (7) and composition (8); stops at the first failure
cd "/mnt/filestorage/users/Martín Suárez Álvarez (marsua)/sc/KKIK_parse"
bash 6_annotation/run_Stromal.sh > 6_annotation/nh_Stromal.out 2>&1
grep -q "EXIT: 0" 6_annotation/nh_Stromal.out || { echo "6_annotation failed"; echo "EXIT: 1"; exit 1; }
bash 7_merge/run_merge.sh > 7_merge/nh_merge.out 2>&1
grep -q "EXIT: 0" 7_merge/nh_merge.out || { echo "7_merge failed"; echo "EXIT: 1"; exit 1; }
bash 8_composition/run_composition.sh > 8_composition/nh_composition.out 2>&1
grep -q "EXIT: 0" 8_composition/nh_composition.out || { echo "8_composition failed"; echo "EXIT: 1"; exit 1; }
echo "EXIT: 0"; date
