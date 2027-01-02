cd /home/claude/v2;mkdir -p out;export NUMBA_NUM_THREADS=1
while :;do k="";for i in $(seq 0 18);do mkdir out/lock$i 2>/dev/null && { k=$i;break; };done;[ -z "$k" ]&&break;python3 render.py $k >out/$k.log 2>&1 && touch out/$k.ok;done
