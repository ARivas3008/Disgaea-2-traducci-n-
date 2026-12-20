#!/bin/bash
set -eu
cd "$(dirname "$0")"
ROOT="$PWD"
D="$ROOT/$1"; PORT="$2"; ISO="$(realpath "$3")"; shift 3
mkdir -p "$D"/{frames,home,config,share} "$D/config/ppsspp/PSP/SYSTEM" "$D/share/ppsspp/PSP/SAVEDATA"
cat > "$D/remote.ini" <<EOF
[General]
RemoteDebuggerOnStartup=True
RemoteDebuggerLocal=True
[Network]
RemoteDebuggerOnStartup=True
RemoteDebuggerLocal=True
RemoteISOPort=$PORT
RemoteShareOnStartup=False
[Graphics]
InternalResolution=1
VSyncInterval=0
FrameSkip=0
EOF
cp "$D/remote.ini" "$D/config/ppsspp/PSP/SYSTEM/ppsspp.ini"
cp "$D/remote.ini" "$D/config/ppsspp/ppsspp.ini"
[ -f "$D/save.zip" ] && unzip -qo "$D/save.zip" -d "$D/config/ppsspp/PSP/SAVEDATA" || :
APP="$ROOT/runtime/AppDir"
export HOME="$D/home" XDG_CONFIG_HOME="$D/config" XDG_DATA_HOME="$D/share" SDL_VIDEODRIVER=offscreen SDL_AUDIODRIVER=dummy LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=2 QA_DIR="$D/frames" QA_TRACE="$D/io.tsv" QA_GL_TRACE="$D/gl.tsv" QA_ISO="$ISO" LD_PRELOAD="$ROOT/hook.so"
exec "$APP/shared/lib/ld-linux-x86-64.so.2" --library-path "$APP/shared/lib" "$APP/shared/bin/PPSSPPSDL" --appendconfig="$D/remote.ini" --graphics=gles --windowed --xres 480 --yres 272 "$@" "$ISO"
