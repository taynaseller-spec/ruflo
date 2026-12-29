V=../video-madame-economica-v2.mp4
seq ${1:-0} 3 | awk '{print $1,$1*185,($1+1)*185}' | xargs -P4 -L1 python3 -I fin.py r
for n in 0 1 2 3;do echo "file p$n.mp4";done > l.txt
G=$(ffmpeg -nostats -i m.wav -af ebur128=framelog=quiet -f null - 2>&1 | awk '/ I:/{printf "%.1f",-12.6-$2}')
ffmpeg -v error -y -f concat -i l.txt -i m.wav -filter_complex "[1:a]volume=${G}dB,aresample=192000,alimiter=limit=0.72:level=false:attack=3:release=80,aresample=48000,apad[s]" -map 0:v -map "[s]" -shortest -c:v copy -c:a aac -b:a 256k -movflags +faststart $V
