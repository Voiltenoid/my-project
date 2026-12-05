"""AgentDesk CLI."""
import json
import argparse


def main():
    p = argparse.ArgumentParser(prog="agentdesk")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--task", required=True)
    r.add_argument("--max-steps", type=int, default=12)
    args = p.parse_args()
    if args.cmd == "run":
        from .agent import AgentDesk
        from .tools import make_tools

        desk = AgentDesk(tools=make_tools(), max_steps=args.max_steps)

        def decide(task, obs, history):
            # LLM adapter plugs here: model picks tool call from obs
            return {"tool": "click", "args": {"window": "Calculator", "ref": "e74"}}

        result = desk.run(task=args.task, decide=decide)
        print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
