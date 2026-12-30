seq 0 3 | xargs -P4 -I{} sh -c 'python3 -I fin.py r {} $(({}*111)) $(( ({}+1)*111<442 ? ({}+1)*111 : 442 ))'
for n in 0 1 2 3;do echo "file p$n.mp4";done > l.txt;V=../video-refeicoes-musculo-v1.mp4
ffmpeg -v error -y -f concat -i l.txt -i src/v.mov -map 0:v -map 1:a:0 -af volume=-0.6dB,aresample=48000,apad -shortest -c:v copy -c:a aac -b:a 256k -movflags +faststart $V
ffprobe -v error -count_packets -show_entries stream=codec_name,nb_read_packets,duration -of csv $V
