#!/bin/bash
cd /home/claude/th/game && npx esbuild src/main.js --bundle --outfile=public/game.js --format=iife --target=chrome100 ${1:+--minify} 2>&1 | grep -iE -A4 "error|warn"
python3 - <<'P'
s=open('index.src.html').read(); f=open('fonts.css').read() if __import__('os').path.exists('fonts.css') else ''; open('public/index.html','w').write(s.replace('/*FONTS*/',f))
P
