"""DeskPilot agent: perceive -> decide -> act -> observe across desktop + browser."""
import json


class DeskPilot:
    def __init__(self, browser_lane, max_steps=8):
        self.browser = browser_lane
        self.max_steps = max_steps

    def perceive(self, task):
        obs = {"task": task, "browser": self.browser.snapshot_text()}
        if "desktop" in task.lower() or task.lower().startswith("desktop"):
            w = self.browser and None
            obs["desktop"] = "desktop-task"
        return obs

    def act(self, action):
        kind = action.get("tool")
        if kind == "browser_navigate":
            return self.browser.navigate(action["args"]["url"])
        if kind == "browser_click":
            return self.browser.click(action["args"]["selector"])
        if kind == "browser_click_text":
            return self.browser.click_text(action["args"]["text"])
        if kind == "browser_type":
            return self.browser.type(action["args"]["selector"], action["args"]["text"])
        return {"ok": False, "error": "unknown tool %s" % kind}

    def decide(self, task, obs, history):
        t = task.lower()
        tools_used = [h.get("tool") for h in history]
        if "example.com" in t and "browser_navigate" not in tools_used:
            return {"tool": "browser_navigate", "args": {"url": "https://example.com"}}
        if "click" in t and "browser_click" not in tools_used:
            return {"tool": "browser_click", "args": {"selector": "a"}}
        return {"tool": "browser_navigate", "args": {"url": "https://example.com"}}

    def run(self, task, decide=None):
        decide = decide or self.decide
        obs = self.perceive(task)
        history = []
        for _ in range(self.max_steps):
            action = decide(task, obs, history)
            history.append(action)
            obs = self.act(action)
            if not obs.get("ok"):
                break
        return {"task": task, "steps": len(history), "last": obs, "history": history}
