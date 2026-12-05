"""Windows input layer for AgentDesk.

Ports the fast lanes from swarm.py:
  post : PostMessage-based clicks straight into the target window proc.
  uia  : UI Automation pattern activation.
"""
import ctypes, ctypes.wintypes as wt
import uiautomation as auto

user32 = ctypes.WinDLL("user32", use_last_error=True)
WM_MOUSEMOVE, WM_LBUTTONDOWN, WM_LBUTTONUP = 0x0200, 0x0201, 0x0202
MK_LBUTTON = 0x0001


def screen_to_client(hwnd, x, y):
    pt = wt.POINT(int(x), int(y))
    user32.ScreenToClient(hwnd, ctypes.byref(pt))
    return pt.x, pt.y


def post_click(hwnd, cx, cy):
    """Virtual cursor: post a full click without touching the hardware cursor."""
    cx, cy = int(cx), int(cy)
    lp = ((cy & 0xFFFF) << 16) | (cx & 0xFFFF)
    user32.PostMessageW(hwnd, WM_MOUSEMOVE, 0, lp)
    user32.PostMessageW(hwnd, WM_LBUTTONDOWN, MK_LBUTTON, lp)
    user32.PostMessageW(hwnd, WM_LBUTTONUP, 0, lp)
    return True


def uia_activate(ctrl, prefer=None):
    """Fire the best available UIA activation pattern. Returns method name."""
    calls = [
        ("invoke", "GetInvokePattern", "Invoke"),
        ("toggle", "GetTogglePattern", "Toggle"),
        ("select", "GetSelectionItemPattern", "Select"),
        ("expand", "GetExpandCollapsePattern", "Expand"),
        ("legacy", "GetLegacyIAccessiblePattern", "DoDefaultAction"),
    ]
    if prefer:
        calls = [c for c in calls if c[0] == prefer] or calls
    for name, fn, meth in calls:
        try:
            p = getattr(ctrl, fn)()
            if p:
                getattr(p, meth)()
                return name
        except Exception:
            pass
    return None


def uia_root_for(hwnd):
    ctrl = auto.ControlFromHandle(hwnd)
    if ctrl is None:
        ctrl = auto.GetRootControl().ControlFromHandle(hwnd)
    return ctrl


def find_window(substr):
    """Best window for a substring (exact > prefix > shortest > biggest)."""
    s = (substr or "").lower()
    found = []
    for w in _enum_visible():
        t = w["title"].lower()
        cls = w["class"].lower()
        if s in t or s in cls:
            tier = 0 if t == s else (1 if t.startswith(s) else 2)
            found.append((tier, len(t), -w["rect"][2] * w["rect"][3], w))
    if not found:
        return None
    found.sort(key=lambda x: (x[0], x[1], x[2]))
    return found[0][3]


def _enum_visible():
    out = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
    def _cb(hwnd, _):
        try:
            u = ctypes.WinDLL("user32", use_last_error=True)
            if not u.IsWindowVisible(hwnd):
                return True
            n = u.GetWindowTextLengthW(hwnd)
            if not n:
                return True
            buf = ctypes.create_unicode_buffer(n + 1)
            u.GetWindowTextW(hwnd, buf, n + 1)
            r = wt.RECT()
            u.GetWindowRect(hwnd, ctypes.byref(r))
            if r.right - r.left < 40 or r.bottom - r.top < 40:
                return True
            out.append({"hwnd": int(hwnd), "title": buf.value,
                        "class": "", "rect": [r.left, r.top, r.right - r.left, r.bottom - r.top]})
            cls = ctypes.create_unicode_buffer(256)
            u.GetClassNameW(hwnd, cls, 256)
            out[-1]["class"] = cls.value
        except Exception:
            pass
        return True

    user32.EnumWindows(_cb, 0)
    return out
