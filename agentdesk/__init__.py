"""AgentDesk - an AI desktop agent that drives a Windows session.

Core idea: the OS only exposes ONE physical cursor, so AgentDesk runs N
*virtual cursors* via:

  * post  : PostMessage(WM_LBUTTONDOWN/UP) straight into the target window
           (thread-safe, truly parallel, ~1000 clicks/sec, cursor never moves)
  * uia  : UI Automation pattern invoke (Invoke/Toggle/Selection...)
           (direct COM, no hit-testing, no focus stealing)

An agent loop sits on top: perceive -> decide -> act -> observe.
"""

__version__ = "0.1.0"
