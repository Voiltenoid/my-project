"""AgentDesk tools: the agent-facing action space."""
import json


class Tool:
    name = ""
    description = ""
    parameters = {}
    handler = None

    def execute(self, args):
        if self.handler is None:
            raise NotImplementedError(self.name)
        return self.handler(args)


def _click(args):
    # args: {window, ref|name|coords:{x,y}}
    # returns observation dict
    from . import input as inp
    win = inp.find_window(args.get("window", ""))
    if not win:
        return {"ok": False, "error": "window not found: %s" % args.get("window")}
    hwnd = win["hwnd"]
    rc = win["rect"]
    if "coords" in args:
        x, y = args["coords"]["x"], args["coords"]["y"]
    else:
        el = _resolve_ref(args, win)
        x, y = el["rect"]["l"] + el["rect"]["w"] / 2, el["rect"]["t"] + el["rect"]["h"] / 2
    inp.post_click(hwnd, x, y)
    return {"ok": True, "clicked": {"x": x, "y": y, "window": win["title"]}}


def _resolve_ref(args, win):
    import uiautomation as auto
    root = auto.ControlFromHandle(win["hwnd"])
    if args.get("ref"):
        # walk by ref index into snapshot order
        from .perception import walk
        els = walk(root)
        return els[int(args["ref"][1:])]
    q = (args.get("name") or "").lower()
    from .perception import walk
    for e in walk(root):
        if q and q in e["name"].lower():
            return e
    raise KeyError("no element matches %r" % args.get("name"))


def _type(args):
    import pyautogui
    pyautogui.FAILSAFE = False
    pyautogui.PAUSE = 0
    pyautogui.write(args.get("text", ""), interval=0.0)
    return {"ok": True, "typed": args.get("text")}


def _key(args):
    import pyautogui
    combo = args.get("combo", "enter")
    parts = [p for p in combo.replace(" ", "").split("+") if p]
    pyautogui.hotkey(*parts)
    return {"ok": True, "sent": parts}


def make_tools():
    click_tool = Tool(name="click", description="Click an element or coordinates on a window.",
                      parameters={"type": "object",
                                  "properties": {"window": {"type": "string"},
                                                 "ref": {"type": "string"},
                                                 "name": {"type": "string"},
                                                 "coords": {"type": "object"}}},
                      handler=_click)
    type_tool = Tool(name="type", description="Type text into the focused control.",
                     parameters={"type": "object", "properties": {"text": {"type": "string"}}},
                     handler=_type)
    key_tool = Tool(name="key", description="Send a key combo (e.g. ctrl+s, enter, 7).",
                    parameters={"type": "object", "properties": {"combo": {"type": "string"}}},
                    handler=_key)
    return [click_tool, type_tool, key_tool]


def tool_schemas(tools):
    return [{"name": t.name, "description": t.description, "input_schema": t.parameters}
            for t in tools]
