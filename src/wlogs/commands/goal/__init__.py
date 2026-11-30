from .list import parse_list_goals
from .add import parse_add_goal
from .count import parse_count_goal

def parse_goal(subparsers):
    goal_parser = subparsers.add_parser('goal')
    goal_subparsers = goal_parser.add_subparsers(dest='subcommand')
    parse_list_goals(goal_subparsers)
    parse_add_goal(goal_subparsers)
    parse_count_goal(goal_subparsers)
