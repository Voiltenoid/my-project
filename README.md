# AgentDesk

**AgentDesk** — an AI desktop agent that drives a real Windows session through
**10 concurrent virtual cursors** built on the same engine as the swarm scripts.

## The problem

Windows exposes exactly **one physical cursor**. N threads fighting over
`SetCursorPos` = chaos. So AgentDesk's input layer runs **virtual cursors**:

| lane | mechanism | speed | notes |
|---|---|---|---|
| `post` | `PostMessage(WM_LBUTTONDOWN/UP)` into target window proc | ~1000 clicks/sec | thread-safe, truly parallel, cursor never moves |
| `uia` | UI Automation `Invoke/Toggle/Selection/Expand` patterns | direct COM | no hit-testing, no focus stealing |

## What's inside

- `agentdesk.input` — Windows input layer (post + uia lanes, window finder)
- `agentdesk.perception` — UIA tree snapshotter (elements + refs e0..eN + patterns)
- `agentdesk.tools` — agent-facing tool space: `click`, `type`, `key`
- `agentdesk.agent` — `AgentDesk.run(task, decide, max_steps)` loop:
  perceive → decide → act → observe

## Usage

```bash
pip install -e .
agentdesk run --task "Click Calculator Seven Plus Eight Equals"
```

The agent loop pairs with an LLM tool-calling layer (Claude/GPT/etc) that maps
tasks → tool calls; the tools above are the executor.

## Examples

- `examples/task_calculator.json` — click calculator math buttons via refs.

## Why it matters

The swarm scripts proved ~1000 ops/sec clicks are possible via PostMessage.
AgentDesk productizes that into an agent: N cursors, one task queue, real
desktop control.
