"""AgentDesk agent loop: perceive -> decide -> act -> observe."""
import json


class AgentDesk:
    def __init__(self, tools, max_steps=12, log=None, perceive=None, executor=None):
        self.tools = tools
        self.max_steps = max_steps
        self.log = log or (lambda *a, **k: None)
        self.perceive = perceive or (lambda: {"elements": []})
        self.executor = executor or self._default_execute

    def perceive(self):
        return self.perceive()

    def _default_execute(self, action):
        tool = next((t for t in self.tools if t.name == action.get("tool")), None)
        if not tool:
            return {"ok": False, "error": "unknown tool %s" % action.get("tool")}
        args = action.get("args") or {}
        result = tool.execute(args)
        result["tool"] = action.get("tool")
        result["action"] = action
        return result

    def run(self, task, decide, max_steps=None):
        """decide(task, observation, history) -> action dict. Loop until done/error/limit."""
        self.max_steps = max_steps or self.max_steps
        obs = self.perceive()
        history = []
        for step in range(self.max_steps):
            self.log("step %d | task: %s | obs keys: %s" % (step, task, sorted(obs)))
            action = decide(task, obs, history)
            history.append(action)
            obs = self.executor(action)
            if not obs.get("ok") or obs.get("done") or obs.get("error"):
                break
            if step == self.max_steps - 1:
                break
        return {"task": task, "steps": len(history), "last_observation": obs,
                "history": history}
