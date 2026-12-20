#!/bin/bash
set -eu
ROOT="$(cd "$(dirname "$0")/../.." && pwd)";R="$ROOT/investigation/a09e/runtime";D="$ROOT/investigation/buffer_qa/$1"
case "$1" in A09H*) ISO="$ROOT/investigation/pmf_qa/A09H.iso";; JP*) ISO="$ROOT/investigation/JP.iso";; *) exit 2;; esac
mkdir -p "$D/frames" "$D/home" "$D/config" "$D/data"
cat > "$D/remote.ini" <<EOF
[General]
RemoteDebuggerOnStartup = True
RemoteDebuggerLocal = True
RemoteISOPort = $2
RemoteShareOnStartup = False
CheckForNewVersion = False
[Network]
RemoteDebuggerOnStartup = True
RemoteDebuggerLocal = True
RemoteISOPort = $2
[Graphics]
InternalResolution = 1
VSyncInterval = 0
EOF
mkdir -p "$D/config/ppsspp/PSP/SYSTEM"; cp "$D/remote.ini" "$D/config/ppsspp/PSP/SYSTEM/ppsspp.ini"
L="$R/AppDir/shared/lib";B="$R/AppDir/shared/bin/PPSSPPSDL";cd "$R"
env HOME="$D/home" XDG_CONFIG_HOME="$D/config" XDG_DATA_HOME="$D/data" SDL_VIDEODRIVER=offscreen SDL_AUDIODRIVER=dummy LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=2 QA_DIR="$D/frames" QA_ISO="$ISO" QA_TRACE="$D/io.tsv" QA_GL_TRACE="$D/gl.tsv" LD_PRELOAD="$ROOT/investigation/buffer_qa/hook_fbo.so" "$L/ld-linux-x86-64.so.2" --library-path "$L" "$B" --appendconfig="$D/remote.ini" --graphics=gles --windowed --xres 480 --yres 272 "$ISO" > "$D/emulator.log" 2>&1
