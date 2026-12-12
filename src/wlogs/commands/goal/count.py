import calendar
from datetime import datetime

from wlogs.utils.crud import get_record_by_code


def get_todays_target(goal):
    target = int(goal["target"])
    date_target = datetime.fromisoformat(goal["deadline"])
    month = date_target.month
    year = date_target.year
    days_in_month = calendar.monthrange(year, month)[1]
    daily_target = target / days_in_month
    current_day = datetime.now().day
    current_target = daily_target * current_day
    return current_target


def get_words_written(sessions: list[dict[str, str | int]]):
    count = 0
    if len(sessions) > 0:
        for s in sessions:
            count += int(s["words"])
    return count


def get_updated_target(words: int, deadline: str, target: int):
    today = datetime.now().astimezone()
    target_date = datetime.fromisoformat(deadline).astimezone()
    days_remaining = (target_date - today).days + 1
    words_remaining = target - words
    daily_target = words_remaining / days_remaining
    return daily_target


def count_goal(args):
    goal = get_record_by_code(args.code, "goals")
    current_words = get_words_written(goal["sessions"])
    if (
        datetime.now().astimezone()
        > datetime.fromisoformat(goal["deadline"]).astimezone()
    ):
        print(
            f"\nThis goal was completed with a success percentage of {round(current_words / int(goal['target']) * 100, 2)}%!\n"
        )
    else:
        optimum_daily = get_todays_target(goal)
        revised_daily = get_updated_target(
            current_words, goal["deadline"], goal["target"]
        )
        print(f"\nYou have written {current_words:,} words in {goal['name']}")
        print(
            f"\nYou are at {round(current_words / int(goal['target']) * 100, 2)}% of your {goal['target']:,} word goal!"
        )
        print(
            f"Based on your original goal, your optimum target for today is: {round(optimum_daily)} words\n"
        )
        if current_words > optimum_daily:
            print("You're ahead of schedule. Congratulations!")
        else:
            print(
                f"You're running a little behind your planned progress, but you can still catch up! Here's your revised goal for today: {round(revised_daily)} words\n"
            )


def parse_count_goal(goal_subparsers):
    count_parser = goal_subparsers.add_parser("count")
    count_parser.add_argument("--code", "-c", required=True)
    count_parser.set_defaults(func=count_goal)
