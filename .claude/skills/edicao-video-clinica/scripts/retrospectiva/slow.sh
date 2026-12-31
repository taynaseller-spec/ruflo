# take do dente a 80%: 3 partes em paralelo, quadros intermediarios por movimento
mkdir -p fs; rm -f fs/*
for p in 0 1 2;do s=$(python3 -c "print(.1+$p*26*.8/30)")
ffmpeg -v error -y -ss $s -t 1.1 -i src/f.v -vf "scale=1080:1920:flags=lanczos,setpts=PTS/0.8,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1" -frames:v 26 -q:v 2 fs/$p%02d.jpg & done; wait
ls fs|wc -l
