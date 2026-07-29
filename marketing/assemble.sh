#!/bin/bash
set -e
cd /tmp/claude-0/-home-user-partner-progress-app/6a2bffe6-4cea-5b69-81bb-95251557ed0e/scratchpad
S=stills
FPS=30
# durations
D1=3.6; D2=4.2; D3=4.8; D4=4.8; D5=5.2
T=0.45
# xfade offsets
O1=$(python3 -c "print(round($D1-$T,3))")
O2=$(python3 -c "print(round($D1-$T + $D2-$T,3))")
O3=$(python3 -c "print(round($D1-$T + $D2-$T + $D3-$T,3))")
O4=$(python3 -c "print(round($D1-$T + $D2-$T + $D3-$T + $D4-$T,3))")
echo "offsets: $O1 $O2 $O3 $O4"

# Ken Burns: zi=zoom in, zo=zoom out. prescale 2160x3840 for crisp subpixel motion.
zi() { echo "scale=2160:3840,zoompan=z='min(1.001+0.00058*on,1.075)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)-0.12*on':fps=$FPS:s=1080x1920,setsar=1,format=yuv420p"; }
zo() { echo "scale=2160:3840,zoompan=z='max(1.075-0.00058*on,1.0)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)+0.12*on':fps=$FPS:s=1080x1920,setsar=1,format=yuv420p"; }
zc() { echo "scale=2160:3840,zoompan=z='min(1.001+0.00040*on,1.05)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':fps=$FPS:s=1080x1920,setsar=1,format=yuv420p"; }

ffmpeg -y \
 -framerate $FPS -loop 1 -t $D1 -i $S/01_hook.png \
 -framerate $FPS -loop 1 -t $D2 -i $S/02_start.png \
 -framerate $FPS -loop 1 -t $D3 -i $S/03_grow.png \
 -framerate $FPS -loop 1 -t $D4 -i $S/04_bigger.png \
 -framerate $FPS -loop 1 -t $D5 -i $S/05_cta.png \
 -filter_complex "
 [0:v]$(zi)[v0];
 [1:v]$(zo)[v1];
 [2:v]$(zi)[v2];
 [3:v]$(zo)[v3];
 [4:v]$(zc)[v4];
 [v0][v1]xfade=transition=fade:duration=$T:offset=$O1[x1];
 [x1][v2]xfade=transition=fade:duration=$T:offset=$O2[x2];
 [x2][v3]xfade=transition=fade:duration=$T:offset=$O3[x3];
 [x3][v4]xfade=transition=fade:duration=$T:offset=$O4[vout]
 " -map "[vout]" -r $FPS -c:v libx264 -pix_fmt yuv420p -crf 18 -preset medium \
 -movflags +faststart greenline_tiktok_nomusic.mp4 >/tmp/asm.log 2>&1 || { tail -30 /tmp/asm.log; exit 1; }
echo "=== nomusic built ==="
ffprobe -v error -show_entries format=duration -show_entries stream=width,height,r_frame_rate,codec_name -of default=noprint_wrappers=1 greenline_tiktok_nomusic.mp4
