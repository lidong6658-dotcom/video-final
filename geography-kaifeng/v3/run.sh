#!/bin/bash
cd /home/claude/v3; A=$1
for ((a=1878+A*560;a<10830;a+=1120));do b=$((a+560));[ $b -gt 10830 ]&&b=10830;f=$(printf q%05d.mp4 $a);[ -f $f ]||python3 rest.py r $a $b >>/tmp/run$A.log 2>&1;done
