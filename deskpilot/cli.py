"""DeskPilot CLI."""
import argparse
import json


def main():
    p = argparse.ArgumentParser(prog="deskpilot")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--task", required=True)
    r.add_argument("--max-steps", type=int, default=6)
    args = p.parse_args()
    if args.cmd == "run":
        from .browser import BrowserLane
        from .agent import DeskPilot
        lane = BrowserLane(headless=False)
        desk = DeskPilot(lane, max_steps=args.max_steps)
        result = desk.run(task=args.task, decide=desk.decide)
        print(json.dumps(result, default=str, indent=2))
        lane.close()


if __name__ == "__main__":
    main()
