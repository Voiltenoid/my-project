"""Perception: snapshot the UIA tree into a compact element list for an agent."""
import json
import uiautomation as auto


def _rect(r):
    return {"l": r.left, "t": r.top, "w": r.right - r.left, "h": r.bottom - r.top}


def walk(ctrl, depth=0, max_depth=14, rows=None, path=()):
    if rows is None:
        rows = []
    if depth > max_depth:
        return rows
    try:
        name = ctrl.Name or ""
        aid = ctrl.AutomationId or ""
        if name or aid:
            try:
                off = bool(ctrl.IsOffscreen)
            except Exception:
                off = True
            rows.append({
                "ref": "e%d" % len(rows), "d": depth, "type": ctrl.ControlTypeName,
                "name": name, "aid": aid, "off": off,
                "path": list(path), "rect": _rect(ctrl.BoundingRectangle)})
        for i, c in enumerate(ctrl.GetChildren()):
            walk(c, depth + 1, max_depth, rows, path + (i,))
    except Exception:
        pass
    return rows


def snapshot(hwnd):
    root = auto.ControlFromHandle(hwnd)
    if root is None:
        root = auto.GetRootControl().ControlFromHandle(hwnd)
    els = walk(root)
    actionable = {"ButtonControl", "CheckBoxControl", "RadioButtonControl",
                  "MenuItemControl", "SplitButtonControl", "HyperlinkControl",
                  "ListItemControl", "TabItemControl", "TreeItemControl",
                  "DataItemControl", "ImageControl"}
    out = []
    for e in els:
        e["patterns"] = []
        if e["type"] in actionable and e["path"]:
            try:
                c = _resolve(root, tuple(e["path"]))
                e["patterns"] = _patterns(c)
            except Exception:
                e["patterns"] = []
        out.append(e)
    return out


def _resolve(root, path):
    c = root
    for i in path:
        c = c.GetChildren()[i]
    return c


def _patterns(ctrl):
    got = []
    for name, fn, meth in (("invoke", "GetInvokePattern", "Invoke"),
                           ("toggle", "GetTogglePattern", "Toggle"),
                           ("select", "GetSelectionItemPattern", "Select"),
                           ("expand", "GetExpandCollapsePattern", "Expand"),
                           ("legacy", "GetLegacyIAccessiblePattern", "DoDefaultAction")):
        try:
            if getattr(ctrl, fn)():
                got.append(name)
        except Exception:
            pass
    return got
