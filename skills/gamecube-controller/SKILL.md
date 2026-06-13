---
name: gamecube-controller
description: >-
  Simulate a Nintendo GameCube controller from the computer via a u1f992/jiangtun
  device (an RP2040 wired to a controller port over Joybus). Use this skill
  whenever the user wants to press buttons, move sticks, navigate the GameCube UI
  from the computer, script controller input, or test homebrew input on real
  hardware — including phrasings like "naciśnij A", "przejdź w dół na padzie",
  "simulate a gamepad", or "drive the controller". Trigger even for a single
  button press.
---

# GameCube controller (jiangtun)

Send controller input to a real GameCube from the computer via a
[u1f992/jiangtun](https://github.com/u1f992/jiangtun) device — an RP2040 wired to
a controller port. `gc_input.py` sends a press, holds it, then releases (jiangtun
latches the last input until the next packet).

## Requirements

A working jiangtun device connected to a controller port, and the **console
powered on**. A ready-made, pre-flashed adapter is available at
[store.webhdx.dev](https://store.webhdx.dev). jiangtun is console-clocked, so it
only responds while the console is polling it — if input seems to do nothing, the
console being off (or not yet at a screen that reads controllers) is the usual
cause.

## Setup

- **No dependencies** — `scripts/gc_input.py` is pure Python 3 standard library.
- Set `GC_INPUT_PORT` to the device's serial port, or let it autodetect. Find it
  with `python3 scripts/gc_input.py --list-ports`. ⚠️ If a USB-UART adapter (e.g.
  a USB Gecko) is also connected, set `GC_INPUT_PORT` explicitly: jiangtun
  enumerates as `usbmodem`/`ttyACM`, FTDI adapters as `usbserial`.

## Commands

```bash
# Buttons (held together if comma-separated): A B X Y START Z L R
python3 scripts/gc_input.py --buttons A
python3 scripts/gc_input.py --buttons A,B

# D-pad: up down left right (+ diagonals upleft upright downleft downright)
python3 scripts/gc_input.py --dpad down --repeat 3      # navigate a menu

# Sticks: --lx/--ly main stick, --cx/--cy C-stick, -100..100 (+ = up/right)
python3 scripts/gc_input.py --ly 100 --hold 500         # main stick full up
python3 scripts/gc_input.py --lx -100 --ly -100         # down-left diagonal

# Hold across several calls, then release everything
python3 scripts/gc_input.py --buttons L --no-release
python3 scripts/gc_input.py --buttons A                 # A while L is held
python3 scripts/gc_input.py --neutral

python3 scripts/gc_input.py --reset                     # soft-reset the console
```

Flags: `--hold MS` (default 120), `--repeat N`, `--gap MS`, `--no-release`,
`--neutral`, `--port DEV`, `--list-ports`. `python3 scripts/gc_input.py --help`
lists all. L/R are digital full presses (NXMC2 carries no analog trigger value).

## Troubleshooting

- **Input does nothing** — the console must be powered and polling (jiangtun is
  inert otherwise); or `GC_INPUT_PORT` points at the wrong device; or the device
  isn't connected (`--list-ports`).
