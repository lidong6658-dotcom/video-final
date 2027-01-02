export DISPLAY=:7; cd /home/claude/geo; k=$1; idx=$2; mkdir -p seq/$k
xdotool mousemove 142 30 click 1; sleep 2.5; xdotool mousemove 190 122 click 1; sleep 5
xdotool mousemove 707 522 click 1; sleep 1.5
xdotool mousemove 1013 522 click 1; sleep 2; xdotool key Home; sleep .5; for ((j=0;j<idx;j++)); do xdotool key Down; sleep .35; done; xdotool key Return; sleep 1.5
xdotool mousemove 958 652 click 1; sleep 1.5; xdotool key Home; sleep .3; xdotool key Return; sleep 1
s(){ xdotool mousemove $1 682 click --repeat 3 1; sleep .4; xdotool key ctrl+a; xdotool type $2; xdotool key Tab; sleep .5; }
s 847 1920; s 930 1080; s 1165 $3
xdotool mousemove 858 747 click 1; sleep 1.5; xdotool type --delay 60 "JPEG"; sleep .5; xdotool key Return; sleep 1
xdotool mousemove 900 587 click 1; xdotool key ctrl+a; xdotool type --delay 15 "/home/claude/geo/seq/$k/f.jpg"; sleep 1
import -window root -crop 560x430+680+375 q_$k.png
