#!/bin/bash
cd "$(dirname "$0")"
L="$PWD/AppDir/shared/lib"
mkdir -p "$PWD/bootz/ppsspp/PSP/SYSTEM"
export HOME="$PWD/bootz" XDG_CONFIG_HOME="$PWD/bootz" SDL_VIDEODRIVER=offscreen SDL_AUDIODRIVER=dummy LIBGL_ALWAYS_SOFTWARE=1 SDL_AUDIO_DRIVER=dummy SDL_VIDEO_DRIVER=offscreen
export PPSSPP_ASSETS="$PWD/AppDir/bin/assets"
timeout 22s "$L/ld-linux-x86-64.so.2" --library-path "$L:$L/pulseaudio" "$PWD/AppDir/shared/bin/PPSSPPSDL" --graphics=gles --windowed --appendconfig="$PWD/config.ini" --loglevel=5 --log="$PWD/bootz/hle.log" "$PWD/A09Z.iso" >bootz/stdout 2>&1
