# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/), and the project adheres to
[Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-06-14

Initial release.

### Added
- `gamecube-test-rig` — orchestrator skill that turns a high-level request like
  "test my app on the console" into a deploy → drive → capture → read-logs
  workflow across the focused skills below.
- `wiiload-deploy` — deploy `.dol`/`.elf` homebrew builds to a Wii/GameCube over
  the network with wiiload.
- `gamecube-controller` — simulate a GameCube controller via a
  [u1f992/jiangtun](https://github.com/u1f992/jiangtun) device (pure Python
  standard library, no dependencies).
- `console-capture` — capture the console's HDMI output with ffmpeg for visual
  feedback.
- `usbgecko` — read serial/debug logs over a USB Gecko adapter (no dependencies).
- Claude Code plugin + single-plugin marketplace, and skills.sh layout
  (`skills.sh.json`) for dual distribution.
- Install-time configuration wizard (`userConfig`) for the jiangtun port, USB
  Gecko port, HDMI capture index, and console IP.
