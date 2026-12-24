#!/bin/bash
set -u
cd "$(dirname "$0")"
name=$1;iso=$2;duration=${3:-20};L="$PWD/AppDir/shared/lib"
mkdir -p "$PWD/emu/$name"
export HOME="$PWD/emu/$name" XDG_CONFIG_HOME="$PWD/emu/$name" SDL_VIDEODRIVER=offscreen SDL_AUDIODRIVER=dummy LIBGL_ALWAYS_SOFTWARE=1
export SDL_AUDIO_DRIVER=dummy SDL_VIDEO_DRIVER=offscreen
export PPSSPP_ASSETS="$PWD/AppDir/bin/assets"
timeout "$duration"s "$L/ld-linux-x86-64.so.2" --library-path "$L:$L/pulseaudio" "$PWD/AppDir/shared/bin/PPSSPPSDL" --graphics=gles --windowed --appendconfig="$PWD/emu/config.ini" --loglevel=5 --log="$PWD/emu/$name/hle.log" "$PWD/$iso" > "emu/$name/stdout" 2>&1
