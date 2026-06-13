---
name: wiiload-deploy
description: >-
  Deploy a homebrew build to a real Nintendo Wii or GameCube over the network
  using wiiload. Use this skill whenever the user wants to push, upload, send, or
  deploy a .dol/.elf build to a console, flash a new build to hardware over the
  network, or says things like "wgraj build na konsolę" / "deploy to the console".
  Covers setting the WIILOAD target (tcp:<ip>) and sending to a console running a
  wiiload receiver (Homebrew Channel, Swiss, or an app's embedded listener on TCP
  4299).
---

# wiiload deploy

Push a homebrew `.dol`/`.elf`/`.zip` build to a Wii or GameCube over the network
with [`wiiload`](https://wiibrew.org/wiki/Wiiload).

## Prerequisites

- **The `wiiload` binary** (ships with devkitPro). `scripts/wiiload_send.sh`
  checks for it and prints an install hint if missing
  (`sudo dkp-pacman -S wiiload`, with devkitPro's `tools/bin` on `PATH`).
- **A running receiver on the console** — the build is sent to a console that is
  already running something that listens for wiiload: the Homebrew Channel
  (Wii), Swiss, or an app with an embedded wiiload listener (TCP 4299). wiiload
  does not cold-boot a console.

## Setup

Set the target with the console's IP (or rely on UDP broadcast on the LAN):

```bash
export WIILOAD=tcp:<console-ip>
```

`wiiload_send.sh` also accepts the IP as a second argument for one-off sends.

## Usage

```bash
./scripts/wiiload_send.sh build/app.dol 192.168.0.50   # set target + send
./scripts/wiiload_send.sh build/app.dol                # uses existing $WIILOAD
```

Equivalent raw command: `WIILOAD=tcp:<ip> wiiload <build.dol>`.

A common loop: build with your project's toolchain → `wiiload_send.sh <dol>` →
the running app/loader reboots into the new build (confirm with the
`console-capture` skill).

## Troubleshooting

- **"can't connect" / timeout** — no receiver running on the console
  (start the Homebrew Channel / Swiss / your app first), wrong IP, or the console
  isn't on the network.
- **`wiiload not found`** — install devkitPro + wiiload (the script prints how).
