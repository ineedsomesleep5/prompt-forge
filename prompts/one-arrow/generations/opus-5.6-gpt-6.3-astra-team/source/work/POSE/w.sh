W () 
{ 
    o=$1;
    n=$2;
    az=$3;
    shift 3;
    rm -f tmp/POSE_w_${o}_*.png;
    venv/Scripts/python.exe tools/q.py cpu --timeout 100 -- --python work/POSE/wsheet.py -- $o $n $az "$@" 2>&1 | grep -E "Error|Q:|line [0-9]";
    na=$(echo $az | tr ',' '\n' | wc -l);
    nn=$(echo $n | tr ',' '\n' | wc -l);
    ffmpeg -v error -y -i tmp/POSE_w_${o}_%02d.png -vf "tile=$((na*2))x$(((nn+1)/2))" -frames:v 1 -q:v 3 work/POSE/v/$o.jpg
}
