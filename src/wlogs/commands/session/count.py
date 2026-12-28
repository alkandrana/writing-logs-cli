import sys
from datetime import datetime, timedelta

import pandas as pd

from wlogs.utils.basic_utils import to_local
from wlogs.utils.crud import get_all_records, get_record_by_code, get_record_by_id
from wlogs.utils.scene_utils import split_compound_id

pd.set_option("display.max_rows", 500)
pd.set_option("display.max_columns", None)


def get_one_session(code: str) -> dict[str, str | int | None]:
    session = get_record_by_code(code, "sessions")
    if not session:
        print(f"Session {code} not found.")
        sys.exit(0)
    return session


def print_sessions(sessions):
    print(f"\n{len(sessions)} sessions match the criteria:\n")
    if len(sessions) > 50:
        choice = input(f"List all {len(sessions)} sessions? (y/n): ")
        if choice.lower() == "n":
            sys.exit(0)
    scenes = get_all_records("scenes")
    print(f"{'Label':<10} {'Date':<15} {'Start':<20} {'Stop':<20} {'Words':<10} {'Scene':<10} {'Type':<15} {'WPM':<10}")
    for s in sessions:
        scene_code = next((sc["code"] for sc in scenes if sc["id"] == s["sceneId"]), "")
        wpm = calc_wpm(s) if s["startTime"] and s["stopTime"] else ""
        print(f"{s['code']:<10} {s['date']:<15} {to_local(s['startTime']) if s['startTime'] else '':<20} {to_local(s['stopTime']) if s['stopTime'] else '':<20} {s['words']:<10} {scene_code:<10} {s['type']:<15} {wpm:<10}")


def build_session_title(session):
    project = get_record_by_id(session["scene"]["projectId"], "projects")["code"]
    scene = session["scene"]["code"]
    date = session["date"]
    duration = round(session["duration"]) if session["duration"] else 0
    title = f"{duration} minute session in {project} {scene} on {date}"
    return title


def get_by_date(date, sessions):
    filtered = [s for s in sessions if s["date"].startswith(date)]
    return filtered


def get_by_scene(sessions, scene_code):
    scene = get_record_by_code(scene_code, "scenes")
    if not scene:
        print(f"Scene {scene} does not exist yet.")
        sys.exit(0)
    scene_id = scene["id"]
    sessions = [s for s in sessions if s["sceneId"] == scene_id]
    return sessions


def get_by_project(sessions, project):
    project_record = get_record_by_code(project, "projects")
    if not project_record:
        print(f"Project {project} does not exist yet.")
        sys.exit(0)
    scene_ids = [sc["id"] for sc in project_record["scenes"]]
    sessions = [s for s in sessions if s["sceneId"] in scene_ids]
    return sessions


def get_by_type(sessions, type_filter):
    sessions = [s for s in sessions if s["type"] in type_filter]
    return sessions


def count_sessions(sessions):
    count = 0
    for ses in sessions:
        count += ses["words"]
    return count

def summarize_by_project(sessions):
    project_summary = {}
    scenes = get_all_records("scenes")
    for s in sessions:
        scene = next((sc for sc in scenes if sc["id"] == s["sceneId"]), None)
        if scene:
            project = split_compound_id(scene["code"])["project"]
            if project not in project_summary:
                project_summary[project] = 0
            project_summary[project] += s["words"]        
    return project_summary

def print_project_summary(project_summary, timeframe):
    print(f"\nProjects worked on in {timeframe}:")
    sorted_summary = sorted(project_summary.items(), key=lambda x: x[1])
    for project, words in sorted_summary:
        print(f"{project.upper()}: {words:,} words")

def calc_wpm(session):
    if not session["startTime"] or not session["stopTime"]:
        print("Wpm cannot be calculated: missing time data")
        sys.exit(1)
    words = session["words"]
    start = datetime.fromisoformat(session["startTime"])
    stop = datetime.fromisoformat(session["stopTime"])
    duration = (stop - start).total_seconds() / 60
    return round(words / duration, 2)


def list_sessions(args):
    sessions = get_all_records("sessions")
    if len(sys.argv) == 1:
        print(
            "No valid filter found. If you want to see data for all sessions, use 'wlogs session count -a/--all'"
        )
        sys.exit(1)
    if args.scene:
        sessions = get_by_scene(sessions, args.scene)
    if args.project:
        sessions = get_by_project(sessions, args.project)
    if args.date:
        sessions = get_by_date(args.date, sessions)
    if args.today:
        date = datetime.strftime(datetime.today().astimezone(), "%Y-%m-%d")
        sessions = get_by_date(date, sessions)
    if args.yesterday:
        date = datetime.strftime(
            datetime.now().astimezone() - timedelta(days=1), "%Y-%m-%d"
        )
        sessions = get_by_date(date, sessions)
    if args.month:
        date = datetime.strftime(datetime.today().astimezone(), "%Y-%m")
        sessions = get_by_date(date, sessions)
    if args.year:
        date = datetime.strftime(datetime.today().astimezone(), "%Y")
        sessions = get_by_date(date, sessions)
    if args.type:
        sessions = get_by_type(sessions, args.type)
    if args.all:
        print(f"WARNING: Found {len(sessions)} sessions in the database.")
        choice = input("Proceed? (y/n): ")
        if choice.lower() == "n":
            sys.exit(0)
    if args.count:
        word_count = count_sessions(sessions)
        print(f"\n{word_count:,} words written in all sessions.")
        sys.exit(0)
    if args.project_summary:
        timeframe = args.date if args.date else "all time"
        project_summary = summarize_by_project(sessions)
        print_project_summary(project_summary, timeframe)
        sys.exit(0)
    print_sessions(sessions)


def parse_count_sessions(session_subparsers):
    count_parser = session_subparsers.add_parser("count")
    count_parser.add_argument(
        "--all", "-a", action="store_true", help="List all sessions in the database"
    )
    count_parser.add_argument("--today", "-t", action="store_true")
    count_parser.add_argument("--yesterday", "-yd", action="store_true")
    count_parser.add_argument("--date", "-d", required=False)
    count_parser.add_argument("--month", "-m", required=False, action="store_true")
    count_parser.add_argument("--year", "-y", required=False, action="store_true")
    count_parser.add_argument("--scene", "-s", required=False)
    count_parser.add_argument("--project", "-p", required=False)
    count_parser.add_argument("--count", "-c", action="store_true", required=False)
    count_parser.add_argument("--wpm", "-w", action="store_true", required=False)
    count_parser.add_argument("--type", "-tp", nargs="*")
    count_parser.add_argument("--project-summary", "-ps", action="store_true", help="Show project summary")
    count_parser.set_defaults(func=list_sessions)
