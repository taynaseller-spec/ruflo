python3 -I au.py
seq 0 7 | xargs -P4 -I{} sh -c 'python3 -I fin.py r {} $(({}*222)) $(( ({}+1)*222<1767 ? ({}+1)*222 : 1767 ))'
for n in 0 1 2 3 4 5 6 7;do echo "file p$n.mp4";done > l.txt
L=$(ffmpeg -nostats -i m0.wav -af ebur128=framelog=quiet -f null - 2>&1 | grep -E "^ +I:" | tail -1 | awk '{print $2}');G=$(python3 -c "print(-13.4-($L))");echo "$L $G"
ffmpeg -v error -y -f concat -i l.txt -i m0.wav -map 0:v -map 1:a -af "volume=${G}dB,alimiter=limit=.72:level=false:attack=3:release=60" -c:v copy -c:a aac -b:a 256k -movflags +faststart $1
