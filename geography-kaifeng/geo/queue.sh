#!/bin/bash
export DISPLAY=:7; cd /home/claude/geo
names=(X E01 E02 E03 E04 E07 E08 E09 E11 E12 E14); declare -A D=([E01]=12 [E02]=12 [E03]=14 [E04]=10 [E07]=14 [E08]=12 [E09]=12 [E11]=16 [E12]=10 [E14]=16)
waitdone(){ local k=$1 last=-1 st=0; while :; do n=$(ls seq/$k | wc -l); if [ $n -eq $last ]; then st=$((st+1)); else st=0; fi; last=$n; [ $n -ge $((D[$k]*30)) ] && [ $st -ge 2 ] && break; [ $st -ge 12 ] && { echo "$k STALL $n"; break; }; sleep 10; done; echo "$k done $n $(date +%T)"; }
waitdone E12; sleep 5
for k in "$@"; do
 for i in "${!names[@]}"; do [ ${names[$i]} = $k ] && idx=$i; done
 mkdir -p seq/$k; xdotool key Escape; sleep 1
 xdotool mousemove 142 30 click 1; sleep 2; xdotool mousemove 190 122 click 1; sleep 4
 xdotool mousemove 707 522 click 1; sleep 1
 xdotool mousemove 1013 522 click 1; sleep 1; xdotool key Home; for ((j=0;j<idx;j++)); do xdotool key Down; sleep .1; done; xdotool key Return; sleep 1
 xdotool mousemove 958 652 click 1; sleep 1; xdotool key Home Return; sleep 1
 args=("$@"); for p in "847 1920" "930 1080" "1165 30"; do set -- $p; xdotool mousemove $1 682 click --repeat 3 1; sleep .3; xdotool key ctrl+a; xdotool type $2; xdotool key Tab; sleep .4; done
 xdotool mousemove 858 747 click 1; sleep 1; xdotool key Home; for j in 1 2 3 4 5 6 7; do xdotool key Down; sleep .1; done; xdotool key Return; sleep 1
 xdotool mousemove 900 587 click 1; xdotool key ctrl+a; xdotool type --delay 12 "/home/claude/geo/seq/$k/f.jpg"; sleep 1
 import -window root -crop 560x430+680+375 q_$k.png
 xdotool mousemove 1098 785 click 1; sleep 45
 import -window root -resize 40% r_$k.png
 waitdone $k; sleep 4
done; echo ALLDONE
