# DeskPilot

**DeskPilot** — an AI desktop + browser agent. Combines:

- **Desktop control lane** (PostMessage / UIA virtual cursors — from the swarm fast lanes)
- **Browser control lane** (Playwright — navigate / click / type / snapshot)
- **Agent loop** (perceive → decide → act → observe)

## Run

```bash
pip install -e .
deskpilot run --task "Open https://example.com and click the first link"
```

## Example task

See `examples/task_browser.txt`.
