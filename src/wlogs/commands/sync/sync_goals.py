import sys
from pathlib import Path
from datetime import datetime
from wlogs.utils.file_search import load_config
from wlogs.commands.sync.sync_sessions import get_records_from_csv
from wlogs.utils.crud import get_all_records, post_record


def convert_local_goal(goal):
    try:
        deadline = datetime.fromisoformat(goal["deadline"]).date().isoformat()
        start = datetime.fromisoformat(goal["start_date"]).date().isoformat()
    except ValueError:
        print(f"Invalid date format. Make sure date inputs are in the form YYYY-MM-DD.")
        sys.exit(1)
    return {
        "name": goal["name"],
        "code": goal["id"],
        "target": int(goal["target"]),
        "deadline": deadline,
        "startDate": start,
    }


def check_sync_goals():
    remote_goals = get_all_records("goals")
    path = Path(load_config()["log_file"]).parent / "goals" / "goals.csv"
    local_goals = get_records_from_csv(str(path))
    goals_to_add = []
    for gl in local_goals:
        goal_exists = any(g for g in remote_goals if g["code"] == gl["id"])
        if not goal_exists:
            goals_to_add.append(gl)
    return goals_to_add


def batch_post_goals(goals_to_add):
    payload = []
    for g in goals_to_add:
        payload = convert_local_goal(g)
        post_record(payload, "goals")


def sync_goals(args):
    goals_to_add = check_sync_goals()
    print(f"{len(goals_to_add)} goals are not in the remote.")
    print(goals_to_add)
    if len(goals_to_add) > 0:
        choice = input("Proceed? (y/n): ")
        if choice.lower() == "y":
            batch_post_goals(goals_to_add)
        print(f"Synced goals: {[g['id'] for g in goals_to_add]}")


def parse_sync_goals(sync_subparsers):
    goal_parser = sync_subparsers.add_parser("goal")
    goal_parser.set_defaults(func=sync_goals)
