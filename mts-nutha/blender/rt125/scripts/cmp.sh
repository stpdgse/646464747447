#!/bin/bash
# side-view comparison against rt_06: ./cmp.sh out.jpg
cd "$(dirname "$0")" && python3 -I build_rt.py 2>&1 | tail -1 && python3 -I ../../common/overlay.py /tmp/claude-0/s/222318570627/scratchpad/rt_side.png ../refs/rt_06.jpg "$1" 806 345 715 0.31 0.6 0.40 3
