---
name: console-capture
description: >-
  Capture and observe a game console's video output via a USB HDMI capture card
  using ffmpeg, so an agent can see what's on screen. Use this skill whenever the
  user wants to screenshot or capture the console screen, get visual feedback
  from hardware, verify on-screen state during a test, or says "pokaż ekran
  konsoli" / "capture the screen". Pairs with controller-input skills to form a
  see-and-react test loop.
---

# Console capture (video feedback)

Grab stills of a console's HDMI output through a USB capture card with ffmpeg —
the rig's feedback channel. Capture before and after an input to verify what
changed on screen.

## Hardware

A USB HDMI capture card. The GameCube has no native HDMI, so you also need an
HDMI adapter for the console's analog/digital AV out (e.g. GCDual, Carby, GCHD).
The console outputs **480p** — make sure the capture card accepts 480p.

## Setup

- **Dependency: ffmpeg.** `scripts/gc_capture.sh` checks for it and prints an
  install hint if missing (`brew install ffmpeg` / `apt install ffmpeg`).
- Set `GC_CAPTURE_INDEX` to your capture device's index. Find it with
  `./scripts/gc_capture.sh --list`. Make sure you pick the capture card, not a
  webcam.

## Usage

```bash
./scripts/gc_capture.sh --list            # list capture devices
./scripts/gc_capture.sh                    # capture to /tmp/gc_frame.png
./scripts/gc_capture.sh /tmp/before.png    # capture to a specific path
```

The script writes a PNG and prints its path; read that image to inspect the
screen. macOS uses avfoundation (the index), Linux uses v4l2 (`/dev/video<index>`).

A typical loop: capture → drive an input (see the `gamecube-controller` skill) →
capture again → compare. Report what you observed from the frames, not just that
the command ran — the screen is the evidence.

## Troubleshooting

- **Black or refused capture** — wrong `GC_CAPTURE_INDEX`, or the card won't
  accept the console's 480p output.
- **`ffmpeg not found`** — install it (the script prints the command).
