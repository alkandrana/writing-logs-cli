from wlogs.utils.crud import get_record_by_code
def count_goal(args):
    goal = get_record_by_code(args.code, "goals")
    words = [s['words'] for s in goal['sessions']]
    count = sum(words)
    print(f"You have written {count:,} words in {goal['name']}")
    print(f"You are at {round(count / goal['target'] * 100, 2)}% of your {goal['target']:,} word goal!")


def parse_count_goal(goal_subparsers):
    count_parser = goal_subparsers.add_parser("count")
    count_parser.add_argument("--code", "-c", required=True)
    count_parser.set_defaults(func=count_goal)
