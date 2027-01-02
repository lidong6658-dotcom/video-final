cd /home/claude/film; mkdir -p out
for k in $(seq $1 2 11); do a=$((k*972)); b=$((a+972)); [ $k -eq 11 ] && b=11655; [ -f out/$k.ok ] || { python3 render.py $a $b out/$k.mp4 > out/$k.log 2>&1 && touch out/$k.ok; }; done
