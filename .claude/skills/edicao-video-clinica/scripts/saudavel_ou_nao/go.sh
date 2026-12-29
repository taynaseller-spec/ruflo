seq 0 7 | xargs -P4 -I{} sh -c 'python3 -I fin.py r {} $(({}*124)) $(( ({}+1)*124<991 ? ({}+1)*124 : 991 ))'
for n in 0 1 2 3 4 5 6 7;do echo "file p$n.mp4";done > l.txt;V=../video-saudavel-ou-nao-v4.mp4
G=$(ffmpeg -nostats -i m0.wav -af ebur128=framelog=quiet -f null - 2>&1 | awk '/ I:/{printf "%.1f",-13.0-$2}')
ffmpeg -v error -y -f concat -i l.txt -i m0.wav -filter_complex "[1:a]volume=${G}dB,aresample=192000,alimiter=limit=0.72:level=false:attack=3:release=80,aresample=48000,apad[s]" -map 0:v -map "[s]" -shortest -c:v copy -c:a aac -b:a 256k -movflags +faststart $V
ffprobe -v error -count_packets -show_entries stream=codec_name,nb_read_packets,duration -of csv $V
