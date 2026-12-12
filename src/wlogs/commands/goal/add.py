from datetime import datetime
from wlogs.utils.crud import post_record
from wlogs.utils.basic_utils import to_zulu

def get_goal_details(code: str) -> dict[str, str | int]:
    name = input("Enter the goal's name: ")
    target = input("Enter the goal's target (in words):")
    deadline = input("Enter end date for the goal (YYYY-MM-DD): ")
    start_date = input("Enter start date for the goal (or press enter to skip)")

    return {
        "code": code,
        "name": name,
        "target": int(target),
        "deadline": datetime.fromisoformat(deadline).date().isoformat(),
        "startDate": datetime.fromisoformat(start_date).date().isoformat() if start_date else ""
    }


def add_goal(args):
    goal = get_goal_details(args.code)
    if goal:
        post_record(goal, "goals")


def parse_add_goal(goal_subparsers):
    add_parser = goal_subparsers.add_parser("add")
    add_parser.add_argument("--code", "-c", required=True)
    add_parser.set_defaults(func=add_goal)
