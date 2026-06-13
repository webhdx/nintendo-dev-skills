#!/usr/bin/env python3
"""Send GameCube controller inputs to a u1f992/jiangtun device over USB serial.

Speaks the NXMC2 binary protocol -- the simplest of the four protocols jiangtun
listens for. It's a fixed 11-byte packet with no text parsing or line endings,
which makes it the most reliable choice for scripted input.

Packet layout (decoded from jiangtun-core/src/nxmc2.c):

    [0]=0xAB  [1]=btn0  [2]=btn1  [3]=hat  [4]=LX  [5]=LY  [6]=CX  [7]=CY  [8..10]=0

    btn0 bits:  Y=0  B=1  A=2  X=3  L=4  R=5  (ZL=6 unused)  Z=7
    btn1 bits:  (minus=0)  Start=1  (Lclick=2 Rclick=3)  Reset=4  (Capture=5)
    hat:        0=up 1=upright 2=right 3=downright 4=down 5=downleft 6=left
                7=upleft 8=neutral
    sticks:     0..255, 128=neutral. The firmware reads Y axes as (255 - byte),
                so this script pre-inverts LY/CY -- you pass intuitive values
                where +Y means "up on screen".

Why press/release is two packets: jiangtun latches the last report it received
and keeps re-sending it to the console forever. A button stays held until you
send a packet that clears it. So a tap is: send pressed packet -> wait -> send
neutral packet. --no-release skips the neutral so you can build chords across
several calls; --neutral sends only the release.

Talks to the serial port through the standard-library termios API, so there is
no third-party dependency to install.
"""

import argparse
import glob
import os
import select
import sys
import termios
import time

BAUD = termios.B115200

BUTTONS = {
    # name -> (byte_index_in_packet, bit)
    "Y": (1, 0), "B": (1, 1), "A": (1, 2), "X": (1, 3),
    "L": (1, 4), "R": (1, 5), "Z": (1, 7),
    "START": (2, 1), "RESET": (2, 4),
}

HAT = {
    "up": 0, "upright": 1, "right": 2, "downright": 3, "down": 4,
    "downleft": 5, "left": 6, "upleft": 7, "neutral": 8,
}

NEUTRAL_PACKET = bytes([0xAB, 0, 0, 8, 128, 128, 128, 128, 0, 0, 0])


def clamp(v, lo=0, hi=255):
    return max(lo, min(hi, v))


def axis_x(value):
    """-100..100 -> 0..255, where +100 is right."""
    return clamp(round(128 + value / 100 * 127))


def axis_y(value):
    """-100..100 -> 0..255 pre-inverted, where +100 is up on screen."""
    return clamp(round(128 - value / 100 * 127))


def build_packet(buttons, dpad, lx, ly, cx, cy):
    btn0 = btn1 = 0
    for name in buttons:
        idx, bit = BUTTONS[name]
        if idx == 1:
            btn0 |= 1 << bit
        else:
            btn1 |= 1 << bit
    hat = HAT[dpad] if dpad else 8
    return bytes([0xAB, btn0, btn1, hat,
                  axis_x(lx), axis_y(ly), axis_x(cx), axis_y(cy), 0, 0, 0])


def candidate_ports():
    ports = []
    for pattern in ("/dev/cu.usbmodem*", "/dev/cu.usbserial*",
                    "/dev/ttyACM*", "/dev/ttyUSB*"):
        ports += sorted(glob.glob(pattern))
    return ports


def _config_port():
    """Read GC_INPUT_PORT from config.env in the skill root, if present."""
    cfg = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "config.env")
    try:
        with open(cfg) as f:
            for line in f:
                line = line.strip()
                if line.startswith("#") or not line.startswith("GC_INPUT_PORT="):
                    continue
                return line.split("=", 1)[1].strip().strip('"').strip("'") or None
    except OSError:
        pass
    return None


def find_port():
    port = (os.environ.get("GC_INPUT_PORT")
            or os.environ.get("CLAUDE_PLUGIN_OPTION_GC_INPUT_PORT")  # plugin install wizard
            or _config_port())
    if port:
        return port
    ports = candidate_ports()
    return ports[0] if ports else None


class Port:
    """Minimal raw serial port over termios (no pyserial needed)."""

    def __init__(self, dev):
        self.fd = os.open(dev, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
        attrs = termios.tcgetattr(self.fd)
        iflag, oflag, cflag, lflag, _ispeed, _ospeed, cc = attrs
        iflag &= ~(termios.IGNBRK | termios.BRKINT | termios.PARMRK
                   | termios.ISTRIP | termios.INLCR | termios.IGNCR
                   | termios.ICRNL | termios.IXON)
        oflag &= ~termios.OPOST
        lflag &= ~(termios.ECHO | termios.ECHONL | termios.ICANON
                   | termios.ISIG | termios.IEXTEN)
        cflag &= ~(termios.CSIZE | termios.PARENB)
        # CLOCAL: ignore modem control lines (USB CDC doesn't assert them).
        cflag |= termios.CS8 | termios.CLOCAL | termios.CREAD
        termios.tcsetattr(self.fd, termios.TCSANOW,
                          [iflag, oflag, cflag, lflag, BAUD, BAUD, cc])
        os.set_blocking(self.fd, True)
        termios.tcflush(self.fd, termios.TCIOFLUSH)

    def write(self, data):
        os.write(self.fd, data)

    def read_for(self, seconds):
        out = b""
        end = time.monotonic() + seconds
        while True:
            remaining = end - time.monotonic()
            if remaining <= 0:
                break
            ready, _, _ = select.select([self.fd], [], [], remaining)
            if not ready:
                continue
            try:
                chunk = os.read(self.fd, 512)
            except OSError:
                break
            if chunk:
                out += chunk
        return out

    def close(self):
        os.close(self.fd)


def parse_buttons(raw):
    if not raw:
        return []
    names = [b.strip().upper() for b in raw.split(",") if b.strip()]
    for n in names:
        if n not in BUTTONS:
            sys.exit(f"error: unknown button '{n}'. "
                     f"Valid: {', '.join(BUTTONS)}")
    return names


def main():
    p = argparse.ArgumentParser(
        description="Send GameCube inputs to a jiangtun device (NXMC2 protocol).")
    p.add_argument("--port", default=None,
                   help="serial device (default: $GC_INPUT_PORT or autodetect)")
    p.add_argument("--buttons", default="",
                   help="comma list held together, e.g. A or A,B or START")
    p.add_argument("--dpad", choices=sorted(HAT), default=None,
                   help="d-pad direction")
    p.add_argument("--lx", type=int, default=0, help="left stick X, -100..100 (+right)")
    p.add_argument("--ly", type=int, default=0, help="left stick Y, -100..100 (+up)")
    p.add_argument("--cx", type=int, default=0, help="C-stick X, -100..100 (+right)")
    p.add_argument("--cy", type=int, default=0, help="C-stick Y, -100..100 (+up)")
    p.add_argument("--hold", type=int, default=120, help="hold time in ms (default 120)")
    p.add_argument("--repeat", type=int, default=1, help="repeat the press N times")
    p.add_argument("--gap", type=int, default=120, help="ms between repeats (default 120)")
    p.add_argument("--reset", action="store_true",
                   help="pulse the console reset line (soft reset)")
    p.add_argument("--no-release", action="store_true",
                   help="leave the input held instead of releasing afterwards")
    p.add_argument("--neutral", action="store_true",
                   help="send a neutral packet (release everything) and exit")
    p.add_argument("--monitor", type=float, metavar="SECONDS", default=None,
                   help="passively print the device's serial log for SECONDS and exit")
    p.add_argument("--list-ports", action="store_true",
                   help="list candidate serial ports and exit")
    args = p.parse_args()

    if args.list_ports:
        ports = candidate_ports()
        print("\n".join(ports) if ports else "(no candidate ports found)")
        return

    port = args.port or find_port()
    if not port:
        sys.exit("error: no serial port found. Pass --port or set $GC_INPUT_PORT "
                 "(see --list-ports).")

    ser = Port(port)
    try:
        if args.monitor is not None:
            data = ser.read_for(args.monitor)
            sys.stdout.write(data.decode("utf-8", "replace"))
            sys.stdout.flush()
            return

        if args.neutral:
            ser.write(NEUTRAL_PACKET)
            return

        buttons = parse_buttons(args.buttons)
        if args.reset:
            buttons = buttons + ["RESET"]
        packet = build_packet(buttons, args.dpad, args.lx, args.ly, args.cx, args.cy)
        for i in range(max(1, args.repeat)):
            ser.write(packet)
            time.sleep(args.hold / 1000)
            if not args.no_release:
                ser.write(NEUTRAL_PACKET)
            if i < args.repeat - 1:
                time.sleep(args.gap / 1000)
    finally:
        ser.close()


if __name__ == "__main__":
    main()
