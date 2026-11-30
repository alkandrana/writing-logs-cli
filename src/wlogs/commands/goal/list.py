import pandas as pd
from datetime import datetime
from wlogs.utils.crud import get_all_records
from wlogs.utils.basic_utils import to_local


def print_goals(goals):
    if len(goals) == 0:
        print("\nNo goals found matching that criterion.")
    else:
        goals = [{
            "code": g['code'],
            "name": g['name'],
            "target": f"{g['target']:,}",
            "startDate": datetime.fromisoformat(g['startDate']).astimezone().strftime("%Y-%m-%d") if g['startDate'] else "",
            "deadline": datetime.fromisoformat(g['deadline']).astimezone().strftime("%Y-%m-%d")
        } for g in goals]
        print(f"\nFound {len(goals)} goals:\n")
        dataframe = pd.DataFrame(goals)
        print(dataframe)

def view_goals(args):
    goals = get_all_records('goals')
    if args.all:
        print_goals(goals)
    else:
        if args.code:
            goals = [g for g in goals if g['code'].lower() == args.code.lower()]
        if args.title:
            goals = [g for g in goals if g['name'].lower() == args.title.lower()]
        if args.month:
            date = datetime.strptime(args.month, "%Y-%m")
            goals = [g for g in goals if date >= datetime.strptime(g['startDate'], "%Y-%m-%d") and date <= datetime.strptime(g['Deadline'], "%Y-%m-%d")]
        print_goals(goals)

def parse_list_goals(goal_subparsers):
    list_parser = goal_subparsers.add_parser('list')
    list_parser.add_argument('--code', '-c', required=False)
    list_parser.add_argument('--title', '-t', required=False)
    list_parser.add_argument('--month', '-m', required=False)
    list_parser.add_argument('--all', '-a', action='store_true', required=False)
    list_parser.set_defaults(func=view_goals)
