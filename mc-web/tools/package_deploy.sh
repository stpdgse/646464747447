#!/bin/bash
# Packages driver/out into deploy/ as chunks under 20 MiB with served extensions (.wasm) for the artifact host.
set -e
cd "$(dirname "$0")/.."
O=driver/out; D=deploy
mkdir -p $D
rm -f $D/wasm*.wasm $D/res*.wasm
gzip -9 -c $O/game-split.wasm | split -b 15000000 -d -a 3 - $D/wasmchunk.
i=0; for f in $D/wasmchunk.*; do mv $f $D/wasm$(printf %03d $i).wasm; i=$((i+1)); done
split -b 11000000 -d -a 3 $O/client-resources.zip $D/reschunk.
i=0; for f in $D/reschunk.*; do mv $f $D/res$(printf %03d $i).wasm; i=$((i+1)); done
cp $O/mcshader.wasm $O/game.wasm-runtime.js tools/mcweb.js tools/mcshader.js tools/mcaudio.js $D/
ls $D | tr '\n' ' '; du -sb $D | cut -f1
