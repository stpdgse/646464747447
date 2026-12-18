#!/bin/bash
# side-view comparison against the near-orthographic photo (grid_s51 coordinates). usage: ./cmp.sh out.jpg
cd "$(dirname "$0")" && python3 -I build_s51.py 2>&1 | tail -1 && python3 -I ../../common/overlay_s51.py /tmp/claude-0/s/222318570627/scratchpad/s51_side.png ../refs/s51_03.jpg "$1"
