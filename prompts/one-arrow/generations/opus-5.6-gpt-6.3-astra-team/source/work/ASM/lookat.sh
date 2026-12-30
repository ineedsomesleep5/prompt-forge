# lookat.sh OUT COLS TW frames..   graded contact sheet from preview v1
o=$1; c=$2; w=$3; shift 3; I=""; O=""; N=""; for f in "$@"; do p=$(printf "render/preview/${TAG:-v1}/F_%04d.exr" $f); [ -f $p ] && { I="$I $p"; O="$O $(printf work/ASM/look/F_%04d.png $f)"; N="$N,$f"; }; done
venv/Scripts/python.exe post/grade.py --shot FILM --frames ${N#,} --in $I --out $O 2>&1 | tail -1; TW=$w venv/Scripts/python.exe work/ASM/montage.py $o $c $O
