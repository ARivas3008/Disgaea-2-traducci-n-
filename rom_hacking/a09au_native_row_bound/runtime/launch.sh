#!/bin/bash
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ver="$1"; d="$ROOT/runtime/$ver"; mkdir -p "$d/home" "$d/cfg" "$d/frames"
cd "$ROOT/emulator/squashfs-root/bin"
export SDL_VIDEODRIVER=offscreen SDL_AUDIODRIVER=dummy LD_PRELOAD="$ROOT/runtime/qa_hook.so" QA_DIR="$d/frames" XDG_CONFIG_HOME="$d/cfg" XDG_DATA_HOME="$d/home" HOME="$d/home"
export SDL_AUDIO_DRIVER=dummy SDL_VIDEO_DRIVER=offscreen
exec "$ROOT/emulator/squashfs-root/lib/ld-linux-x86-64.so.2" --library-path "$ROOT/emulator/squashfs-root/lib" "$ROOT/emulator/squashfs-root/shared/bin/PPSSPPSDL" --graphics=gles --windowed --xres 480 --yres 272 --log="$d/ppsspp.log" "$ROOT/$ver.iso"



