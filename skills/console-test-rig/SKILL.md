---
name: console-test-rig
description: >-
  End-to-end orchestration for testing homebrew on a real Nintendo console
  (GameCube or Wii). Use this skill when the user gives a high-level, multi-step
  hardware-testing request rather than a single action — e.g. "test my app on the
  console", "deploy this build and check it boots", "run through my app's menu on
  real hardware and tell me what's wrong", "przetestuj moją aplikację na konsoli".
  It coordinates the focused rig skills (deploy, controller, screen capture,
  serial logs) into one workflow; reach for the individual skills directly for
  single actions.
---

# Console test rig (orchestrator)

The entry point for testing homebrew on a real Nintendo console — GameCube, or
Wii (which has GameCube controller ports and runs the same deploy/capture/serial
tooling). A request like "test my app on the console" decomposes into steps
handled by four focused skills — use each as the task needs (you rarely need all
four for every request):

| Step | Use the skill | For |
|------|---------------|-----|
| Deploy the build | **`wiiload-deploy`** | push the `.dol`/`.elf` to the running console |
| See the screen | **`console-capture`** | screenshot the HDMI output to inspect state |
| Drive the UI | **`gamecube-controller`** | press buttons / move sticks via jiangtun (into a GameCube controller port — present on GameCube and original Wii) |
| Read debug logs | **`usbgecko`** | tail serial/`gecko_printf` output and exceptions |

## Workflow

For a full "test this build" run:

1. **Make sure the console is on** and at a screen that's running the app (the
   controller and gecko only work while the console is powered and polling).
2. **Deploy** the new build with `wiiload-deploy`.
3. **Capture** the screen (`console-capture`) to confirm it loaded and see the
   start state. Optionally start tailing logs with `usbgecko` in the background.
4. **Drive** the app with `gamecube-controller`, **capturing after each step**
   and watching the gecko logs — compare screens/logs to verify expected behavior.
5. **Report what you observed** from the captures and logs (which screen, what
   changed, any errors) — that's the evidence the build works, not just that the
   commands ran.

## Choosing steps

Map the request to the minimum set of skills:

- "deploy and screenshot the title screen" → `wiiload-deploy` + `console-capture`.
- "press start and tell me what happens" → `gamecube-controller` + `console-capture`.
- "why does my app crash on boot — check the logs" → `usbgecko` (+ `wiiload-deploy`
  if it needs deploying first).
- "run a full smoke test of this build" → all four.

Each focused skill documents its own setup (ports, ffmpeg, wiiload) and is
configured once via the plugin's install prompts or environment variables.
