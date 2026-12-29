printf '0 0 512\n1 512 1025\n2 1025 1537\n3 1537 2050\n4 2050 2204\n5 2204 2442\n' | grep "^[${1:-0-5}]" | xargs -P4 -L1 python3 -I fin.py r
mk(){ for n in $3;do echo "file p$n.mp4";done > l$1.txt
G=$(ffmpeg -nostats -i m$1.wav -af ebur128=framelog=quiet -f null - 2>&1 | awk '/ I:/{printf "%.1f",-13.4-$2}')
ffmpeg -v error -y -f concat -i l$1.txt -i m$1.wav -filter_complex "[1:a]volume=${G}dB,aresample=192000,alimiter=limit=0.72:level=false:attack=3:release=80,aresample=48000,apad[s]" -map 0:v -map "[s]" -shortest -c:v copy -c:a aac -b:a 256k -movflags +faststart ../$2.mp4
ffprobe -v error -count_packets -show_entries stream=codec_name,nb_read_packets,duration -of csv ../$2.mp4;ffmpeg -nostats -i ../$2.mp4 -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E "^ +(I|Peak):"; }
mk 0 video-secar-pochete-v3-completo "0 1 2 3 4 5" & mk 1 video-secar-pochete-v3-sem-refeicao "0 1 2 3 5" & wait
