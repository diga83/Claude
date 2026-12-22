#!/bin/bash
# grade.sh in out : soft bloom, gentle vignette, fine grain
ffmpeg -v error -y -i "$1" -filter_complex "[0]format=gbrp,split[a][b];[b]curves=all='0/0 0.62/0 1/1',gblur=sigma=14[g];[a][g]blend=all_mode=screen:all_opacity=0.55,vignette=PI/5.5,noise=alls=3:allf=t" ${3:-} "$2"
