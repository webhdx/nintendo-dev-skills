#!/usr/bin/env bash
# Capture a single still frame from the USB HDMI capture device.
#
#   ./gc_capture.sh [output.png]   capture one frame (default: /tmp/gc_frame.png)
#   ./gc_capture.sh --list         list available capture devices
#
# Reads GC_CAPTURE_INDEX from the environment (or ../config.env if present).
set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
[ -f "$DIR/config.env" ] && # shellcheck disable=SC1091
  source "$DIR/config.env"

if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "error: ffmpeg not found. Install it:" >&2
  echo "  macOS:  brew install ffmpeg" >&2
  echo "  Linux:  sudo apt install ffmpeg" >&2
  exit 1
fi

IDX="${GC_CAPTURE_INDEX:-${CLAUDE_PLUGIN_OPTION_GC_CAPTURE_INDEX:-0}}"
OS="$(uname -s)"

if [ "${1:-}" = "--list" ]; then
  case "$OS" in
    Darwin) ffmpeg -hide_banner -f avfoundation -list_devices true -i "" 2>&1 \
              | sed -n '/video devices/,/audio devices/p' ;;
    Linux)  command -v v4l2-ctl >/dev/null && v4l2-ctl --list-devices \
              || ls -1 /dev/video* 2>/dev/null || echo "(no /dev/video* found)" ;;
    *) echo "unsupported OS: $OS" >&2; exit 1 ;;
  esac
  exit 0
fi

OUT="${1:-/tmp/gc_frame.png}"
case "$OS" in
  Darwin) ffmpeg -hide_banner -loglevel error -f avfoundation -framerate 30 \
            -i "$IDX" -frames:v 1 -y "$OUT" ;;
  Linux)  ffmpeg -hide_banner -loglevel error -f v4l2 \
            -i "/dev/video${IDX}" -frames:v 1 -y "$OUT" ;;
  *) echo "unsupported OS: $OS" >&2; exit 1 ;;
esac
echo "$OUT"
