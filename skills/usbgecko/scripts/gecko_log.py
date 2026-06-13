#!/usr/bin/env python3
"""Read serial debug logs from a Nintendo GameCube/Wii over a USB Gecko adapter.

The USB Gecko is an FTDI USB-serial device that plugs into a memory-card slot.
libogc's gecko console (`CON_EnableGecko` / `gecko_printf`) and exception dumps
stream out as plain text, which this reads via the standard-library termios API
-- no third-party dependencies.

Note: the USB Gecko is a *different* device than a jiangtun controller. The Gecko
enumerates as an FTDI `usbserial` / `ttyUSB`; jiangtun as an RP2040 `usbmodem` /
`ttyACM`. Set GECKO_PORT explicitly when both are connected.
"""

import argparse
import glob
import os
import select
import sys
import termios
import time

DEFAULT_BAUD = 115200
BAUDS = {
    9600: termios.B9600, 19200: termios.B19200, 38400: termios.B38400,
    57600: termios.B57600, 115200: termios.B115200, 230400: termios.B230400,
}


def candidate_ports():
    # FTDI (Gecko) first, then RP2040-style devices last to avoid grabbing jiangtun.
    ports = []
    for pattern in ("/dev/cu.usbserial*", "/dev/tty.usbserial*", "/dev/ttyUSB*",
                    "/dev/cu.usbmodem*", "/dev/ttyACM*"):
        ports += sorted(glob.glob(pattern))
    return ports


def find_port():
    env = (os.environ.get("GECKO_PORT")
           or os.environ.get("CLAUDE_PLUGIN_OPTION_GECKO_PORT"))  # plugin install wizard
    if env:
        return env
    ports = candidate_ports()
    return ports[0] if ports else None


class Port:
    """Minimal raw serial reader over termios (no pyserial needed)."""

    def __init__(self, dev, baud):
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
        cflag |= termios.CS8 | termios.CLOCAL | termios.CREAD
        speed = BAUDS.get(baud)
        if speed is None:
            os.close(self.fd)
            sys.exit(f"error: unsupported baud {baud}. Try one of: "
                     f"{', '.join(str(b) for b in BAUDS)}")
        termios.tcsetattr(self.fd, termios.TCSANOW,
                          [iflag, oflag, cflag, lflag, speed, speed, cc])
        os.set_blocking(self.fd, True)
        termios.tcflush(self.fd, termios.TCIFLUSH)

    def read_chunk(self, timeout):
        ready, _, _ = select.select([self.fd], [], [], max(0.0, timeout))
        if not ready:
            return b""
        try:
            return os.read(self.fd, 4096)
        except OSError:
            return b""

    def close(self):
        os.close(self.fd)


def main():
    p = argparse.ArgumentParser(
        description="Stream USB Gecko serial logs from a console.")
    p.add_argument("--port", default=None,
                   help="serial device (default: $GECKO_PORT or autodetect)")
    p.add_argument("--baud", type=int, default=DEFAULT_BAUD,
                   help="baud rate (default 115200)")
    p.add_argument("--seconds", type=float, default=None,
                   help="read for N seconds then exit (default: follow until Ctrl-C)")
    p.add_argument("--list-ports", action="store_true",
                   help="list candidate serial ports and exit")
    args = p.parse_args()

    if args.list_ports:
        ports = candidate_ports()
        print("\n".join(ports) if ports else "(no candidate ports found)")
        return

    port = args.port or find_port()
    if not port:
        sys.exit("error: no serial port found. Pass --port or set $GECKO_PORT "
                 "(see --list-ports).")

    ser = Port(port, args.baud)
    end = None if args.seconds is None else time.monotonic() + args.seconds
    try:
        while end is None or time.monotonic() < end:
            timeout = 0.5 if end is None else (end - time.monotonic())
            chunk = ser.read_chunk(timeout)
            if chunk:
                sys.stdout.write(chunk.decode("utf-8", "replace"))
                sys.stdout.flush()
    except KeyboardInterrupt:
        pass
    finally:
        ser.close()


if __name__ == "__main__":
    main()
