"""taskr - a minimal command-line task tracker."""

import argparse
import json
import os
from pathlib import Path


class Storage:
    """JSON-backed task storage."""

    def __init__(self, path=None):
        if path is None:
            path = os.environ.get("TASKR_DB", str(Path.home() / ".taskr" / "tasks.json"))
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.path.write_text("[]")

    def load(self):
        with self.path.open() as f:
            return json.load(f)

    def save(self, tasks):
        with self.path.open("w") as f:
            json.dump(tasks, f, indent=2)

    def add(self, title):
        tasks = self.load()
        task = {"id": len(tasks) + 1, "title": title, "done": False}
        tasks.append(task)
        self.save(tasks)
        return task

    def mark_done(self, task_id):
        tasks = self.load()
        for task in tasks:
            if task["id"] == task_id:
                task["done"] = True
                self.save(tasks)
                return task
        return None

    def all(self):
        return self.load()


def cmd_add(args, storage=None):
    storage = storage or Storage()
    task = storage.add(args.title)
    print(f"Added task #{task['id']}: {task['title']}")


def cmd_list(args, storage=None):
    storage = storage or Storage()
    tasks = storage.all()
    if not tasks:
        print("No tasks.")
        return
    for t in tasks:
        status = "x" if t["done"] else " "
        print(f"[{status}] {t['id']}: {t['title']}")


def cmd_done(args, storage=None):
    storage = storage or Storage()
    task = storage.mark_done(args.id)
    if task is None:
        print(f"No task with id {args.id}.")
    else:
        print(f"Completed task #{task['id']}: {task['title']}")


def cmd_stats(args, storage=None):
    storage = storage or Storage()
    tasks = storage.all()
    total = len(tasks)
    done = sum(1 for t in tasks if t["done"])
    pending = total - done
    print(f"Total: {total} | Pending: {pending} | Done: {done}")


def build_parser():
    parser = argparse.ArgumentParser(prog="taskr", description="Simple task tracker")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Add a task")
    p_add.add_argument("title")
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", help="List all tasks")
    p_list.set_defaults(func=cmd_list)

    p_done = sub.add_parser("done", help="Mark a task as done")
    p_done.add_argument("id", type=int)
    p_done.set_defaults(func=cmd_done)

    p_stats = sub.add_parser("stats", help="Show task metrics")
    p_stats.set_defaults(func=cmd_stats)

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
