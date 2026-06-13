#!/usr/bin/env bash
# Deploy a homebrew build to a console over the network with wiiload.
#
#   ./wiiload_send.sh <build.dol|.elf|.zip> [console-ip]
#
# If [console-ip] is given, sets WIILOAD=tcp:<ip> for this run; otherwise relies
# on an existing $WIILOAD. The console must already be running a wiiload
# receiver (Homebrew Channel, Swiss, or an app's embedded listener on TCP 4299).
set -euo pipefail

if ! command -v wiiload >/dev/null 2>&1; then
  echo "error: wiiload not found. It ships with devkitPro:" >&2
  echo "  install devkitPro, then: sudo dkp-pacman -S wiiload" >&2
  echo "  and ensure its bin is on PATH (e.g. /opt/devkitpro/tools/bin)" >&2
  exit 1
fi

BUILD="${1:?usage: wiiload_send.sh <build.dol|.elf|.zip> [console-ip]}"
[ -f "$BUILD" ] || { echo "error: file not found: $BUILD" >&2; exit 1; }

if [ -n "${2:-}" ]; then
  export WIILOAD="tcp:$2"
elif [ -z "${WIILOAD:-}" ] && [ -n "${CLAUDE_PLUGIN_OPTION_CONSOLE_IP:-}" ]; then
  export WIILOAD="tcp:${CLAUDE_PLUGIN_OPTION_CONSOLE_IP}"   # plugin install wizard
fi
: "${WIILOAD:?set the target: pass a console IP as the 2nd argument, or export WIILOAD=tcp:<ip>}"

echo "deploying $BUILD -> $WIILOAD"
wiiload "$BUILD"
