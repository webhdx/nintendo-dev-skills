# nintendo-dev-skills

Agent skills for **Nintendo Wii / GameCube homebrew development**, usable both as
a [Claude Code](https://docs.claude.com/en/docs/claude-code) plugin and via
[skills.sh](https://www.skills.sh).

> 🚧 Early scaffold. The skills below are stubs; functionality is being migrated in.

## Skills

| Skill | What it does |
|-------|--------------|
| `gamecube-test-rig` | **Orchestrator** — turns "test my app on the console" into a deploy → drive → capture → read-logs workflow using the skills below. |
| `wiiload-deploy` | Deploy a homebrew `.dol`/`.elf` build to a console over the network with wiiload. |
| `gamecube-controller` | Simulate a GameCube controller from the computer via a [u1f992/jiangtun](https://github.com/u1f992/jiangtun) RP2040 device. |
| `console-capture` | Capture a console's HDMI output via a USB capture card for visual feedback. |
| `usbgecko` | Read console serial/debug logs over a USB Gecko (FTDI) adapter. |

Give a high-level request like *"test my app on the console"* and
`gamecube-test-rig` decomposes it across the focused skills; use the focused
skills directly for single actions.

## Install (Claude Code)

```
/plugin marketplace add webhdx/nintendo-dev-skills
/plugin install nintendo-dev-skills@webhdx
```

This installs all three skills; they trigger automatically by task. For local
development without installing:

```
claude --plugin-dir /path/to/nintendo-dev-skills
```

## skills.sh

The repo follows the skills.sh layout (`skills/<slug>/SKILL.md` + `skills.sh.json`
for grouping), so it lists directly on skills.sh.

## Layout

```
.claude-plugin/
├── plugin.json          Claude Code plugin manifest (this repo is one plugin)
└── marketplace.json     Claude Code marketplace catalog
skills/
├── wiiload-deploy/SKILL.md
├── gamecube-controller/SKILL.md
└── console-capture/SKILL.md
skills.sh.json           skills.sh grouping/customization
```

## Configuration

When you install the plugin, Claude Code prompts for the hardware settings via
its configuration dialog (the jiangtun port, USB Gecko port, HDMI capture index,
and console IP) — fill them in once and the skills pick them up. All fields are
optional; leave a port blank to autodetect.

For local use (`--plugin-dir`) or to override, the same values are read from
environment variables: `GC_INPUT_PORT`, `GECKO_PORT`, `GC_CAPTURE_INDEX`,
`CONSOLE_IP`.

## License

GPL-3.0-or-later. The jiangtun firmware is a separate project you flash yourself;
these skills only ship host-side scripts and docs.
