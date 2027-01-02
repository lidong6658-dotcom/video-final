export DISPLAY=:7; cd /home/claude/geo
python3 -c "import shots;shots.still('$1',$2,'tmp.kml')"; mv tmp.kml st.kml; sleep $3
import -window root g_$1_$2.png
