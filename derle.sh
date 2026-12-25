#!/bin/sh
# Derleme: npm i && sh derle.sh
V=$(date +%y%m%d%H%M)
npx esbuild src/ana.js --bundle --minify --format=iife --target=chrome85,safari14.1 --supported:destructuring=true --define:SURUM="\"$V\"" --outfile=oyun.js --log-level=warning && sed "s/v=SURUM/v=$V/" index.src.html > index.html
