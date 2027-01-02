cd /home/claude/geo; export DISPLAY=:7
declare -A D=([E05]=1 [E06]=1 [E13]=1 [E03]=14 [E11]=16 [E14]=16)
w(){ local st=0 last=-1 n; while :; do n=$(ls seq/$1|wc -l); [ $n = $last ] && st=$((st+1)) || st=0; last=$n; [ $n -ge $((D[$1]*30-3)) ] && [ $st -ge 3 ] && break; [ $st -ge 20 ] && { echo "$1 STALL $n"; exit; }; sleep 8; done; echo "$1 done $n $(date +%T)"; sleep 15; }
w E05
for p in "E06 3" "E13 5" "E11 4" "E03 1" "E14 6"; do set -- $p; bash setup.sh $1 $2; xdotool mousemove 1098 785 click 1; sleep 30; w $1; done; echo ALLDONE
