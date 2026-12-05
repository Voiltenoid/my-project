"""Perception for DeskPilot: desktop UIA snapshot + browser page snapshot."""
import json
from . import input as inp
from . import browser as br


def desktop_snapshot(title_substr):
    w = inp.find_window(title_substr)
    return {
        "ok": bool(w),
        "window": w["title"] if w else None,
        "hwnd": w["hwnd"] if w else None,
        "rect": w["rect"] if w else None,
    }


def browser_snapshot(lane):
    return {"ok": lane.page is not None, "text": lane.snapshot_text()}
