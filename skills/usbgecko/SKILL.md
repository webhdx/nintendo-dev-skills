---
name: usbgecko
description: >-
  Read debug logs and serial output from a Nintendo GameCube or Wii over a USB
  Gecko adapter (an FTDI USB-serial device in the memory-card slot). Use this
  skill whenever the user wants to read console logs, capture gecko/printf debug
  output, tail UART/serial output from homebrew, watch exception dumps, or says
  "czytaj logi z konsoli" / "read the gecko logs" / "tail the serial output".
  Trigger for any task about reading a console's serial debug output.
---

# USB Gecko (serial logs)

Stream a GameCube or Wii's debug output over a USB Gecko (FTDI USB-serial)
adapter — useful for libogc's gecko console (`CON_EnableGecko` / `gecko_printf`)
and exception dumps. `gecko_log.py` reads the port with the Python standard
library, so there are no dependencies to install.

## Hardware

A USB Gecko plugged into a memory-card slot. It enumerates on the host as an
**FTDI USB-serial** device (FTDI drivers are built into modern macOS/Linux).

⚠️ This is a **different device and port** than a jiangtun controller: the USB
Gecko is `usbserial`/`ttyUSB`, jiangtun is `usbmodem`/`ttyACM`. When both are
connected, set `GECKO_PORT` explicitly so autodetect doesn't grab the wrong one.

## Setup

- **No dependencies** — pure Python 3 standard library.
- Set `GECKO_PORT` to the FTDI device (macOS `/dev/cu.usbserial-*`, Linux
  `/dev/ttyUSB*`), or let it autodetect. Find it with
  `python3 scripts/gecko_log.py --list-ports`.
- Baud defaults to 115200 (`--baud` to change).

## Usage

```bash
python3 scripts/gecko_log.py --list-ports     # find the port
python3 scripts/gecko_log.py                   # follow (tail) logs until Ctrl-C
python3 scripts/gecko_log.py --seconds 10      # capture for 10s, then exit
python3 scripts/gecko_log.py --port /dev/cu.usbserial-XXXX --baud 115200
```

Use `--seconds N` for a bounded capture (e.g. grab logs across one test action);
use the default follow mode to watch output live. The console must be running
homebrew that writes to the gecko (libogc gecko console enabled).

## Troubleshooting

- **No output** — homebrew isn't writing to the gecko (enable the libogc gecko
  console), wrong `GECKO_PORT`, or wrong baud.
- **Grabbed the wrong device** — you opened the jiangtun `usbmodem` instead of
  the Gecko `usbserial`; set `GECKO_PORT` explicitly (`--list-ports`).
