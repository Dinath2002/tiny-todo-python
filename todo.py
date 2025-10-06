#!/usr/bin/env python3
"""
Tiny To‑Do (Python CLI)
- Zero dependencies (standard library only)
- JSON file storage (tasks.json)
"""
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass, asdict
from datetime import datetime, date
from pathlib import Path
from typing import List, Optional, Literal

STORAGE_FILE = Path(__file__).with_name("tasks.json")

Priority = Literal["low", "medium", "high"]
Status = Literal["pending", "done"]


@dataclass
class Task:
    id: int
    title: str
    created: str  # ISO datetime
    due: Optional[str] = None  # YYYY-MM-DD
    priority: Priority = "medium"
    status: Status = "pending"
    tags: List[str] = None

    def __post_init__(self):
        if self.tags is None:
            self.tags = []


def load_tasks() -> List[Task]:
    if not STORAGE_FILE.exists():
        return []
    with STORAGE_FILE.open("r", encoding="utf-8") as f:
        raw = json.load(f)
    tasks = []
    for t in raw:
        tasks.append(Task(
            id=t["id"],
            title=t["title"],
            created=t.get("created", datetime.utcnow(
            ).isoformat(timespec="seconds")),
            due=t.get("due"),
            priority=t.get("priority", "medium"),
            status=t.get("status", "pending"),
            tags=t.get("tags", []),
        ))
    return tasks


def save_tasks(tasks: List[Task]) -> None:
    with STORAGE_FILE.open("w", encoding="utf-8") as f:
        json.dump([asdict(t) for t in tasks], f, indent=2)


def next_id(tasks: List[Task]) -> int:
    return (max((t.id for t in tasks), default=0) + 1)


def parse_date(s: Optional[str]) -> Optional[str]:
    if not s:
        return None
    try:
        d = datetime.strptime(s, "%Y-%m-%d").date()
        return d.isoformat()
    except ValueError:
        raise SystemExit("Invalid date. Use YYYY-MM-DD.")


def parse_tags(s: Optional[str]) -> List[str]:
    if not s:
        return []
    return [t.strip() for t in s.split(",") if t.strip()]


def priority_order(p: Priority) -> int:
    return {"low": 0, "medium": 1, "high": 2}.get(p, 1)


def is_overdue(t: Task) -> bool:
    if not t.due or t.status == "done":
        return False
    try:
        return date.fromisoformat(t.due) < date.today()
    except ValueError:
        return False


def add_cmd(args):
    tasks = load_tasks()
    t = Task(
        id=next_id(tasks),
        title=args.title,
        created=datetime.utcnow().isoformat(timespec="seconds"),
        due=parse_date(args.due),
        priority=args.priority,
        status="pending",
        tags=parse_tags(args.tags),
    )
    tasks.append(t)
    save_tasks(tasks)
    print(f"Added #{t.id}: {t.title}")


def list_cmd(args):
    tasks = load_tasks()
    # filter by status
    if args.status != "all":
        tasks = [t for t in tasks if t.status == args.status]
    # sort
    key = args.sort
    reverse = args.desc
    if key == "priority":
        tasks.sort(key=lambda t: priority_order(t.priority), reverse=reverse)
    elif key == "due":
        tasks.sort(key=lambda t: (t.due is None, t.due or ""), reverse=reverse)
    elif key == "created":
        tasks.sort(key=lambda t: t.created, reverse=reverse)
    else:
        tasks.sort(key=lambda t: t.id, reverse=reverse)
    # print
    if not tasks:
        print("No tasks.")
        return
    print_table(tasks)


def print_table(tasks: List[Task]) -> None:
    # determine widths
    headers = ["ID", "Title", "Due", "Pri", "Status", "Tags"]
    rows = []
    for t in tasks:
        due = t.due or ""
        pri = t.priority[0].upper()
        tags = ",".join(t.tags)
        title = t.title
        if is_overdue(t):
            title = f"! {title}"
        rows.append([str(t.id), title, due, pri, t.status, tags])

    widths = [max(len(h), *(len(r[i]) for r in rows))
              for i, h in enumerate(headers)]
    def fmt_row(r): return "  ".join(
        s.ljust(widths[i]) for i, s in enumerate(r))

    print(fmt_row(headers))
    print("  ".join("-" * w for w in widths))
    for r in rows:
        print(fmt_row(r))


def set_status(task_id: int, status: Status):
    tasks = load_tasks()
    for t in tasks:
        if t.id == task_id:
            t.status = status
            save_tasks(tasks)
            print(f"Task #{task_id} marked {status}.")
            return
    print(f"Task #{task_id} not found.")


def remove_cmd(args):
    tasks = load_tasks()
    new = [t for t in tasks if t.id != args.id]
    if len(new) == len(tasks):
        print(f"Task #{args.id} not found.")
    else:
        save_tasks(new)
        print(f"Removed #{args.id}.")


def edit_cmd(args):
    tasks = load_tasks()
    for t in tasks:
        if t.id == args.id:
            if args.title is not None:
                t.title = args.title
            if args.due is not None:
                t.due = parse_date(args.due)
            if args.priority is not None:
                t.priority = args.priority
            if args.tags is not None:
                t.tags = parse_tags(args.tags)
            save_tasks(tasks)
            print(f"Updated #{t.id}.")
            return
    print(f"Task #{args.id} not found.")


def clear_cmd(args):
    tasks = load_tasks()
    target = args.status
    if target == "all":
        new = []
    else:
        new = [t for t in tasks if t.status != target]
    removed = len(tasks) - len(new)
    save_tasks(new)
    print(f"Cleared {removed} {target} task(s).")


def export_cmd(args):
    tasks = load_tasks()
    out = Path(args.file)
    with out.open("w", encoding="utf-8") as f:
        json.dump([asdict(t) for t in tasks], f, indent=2)
    print(f"Exported {len(tasks)} task(s) to {out}")


def import_cmd(args):
    src = Path(args.file)
    if not src.exists():
        raise SystemExit(f"File not found: {src}")
    with src.open("r", encoding="utf-8") as f:
        raw = json.load(f)
    tasks = [Task(**t) for t in raw]
    save_tasks(tasks)
    print(f"Imported {len(tasks)} task(s) from {src}")


def build_parser():
    p = argparse.ArgumentParser(description="Tiny To‑Do (Python CLI)")
    sub = p.add_subparsers(dest="cmd", required=True)

    # add
    pa = sub.add_parser("add", help="Add a new task")
    pa.add_argument("title", help="Task title")
    pa.add_argument("--due", help="YYYY-MM-DD")
    pa.add_argument(
        "--priority", choices=["low", "medium", "high"], default="medium")
    pa.add_argument("--tags", help="Comma-separated tags")
    pa.set_defaults(func=add_cmd)

    # list
    pl = sub.add_parser("list", help="List tasks")
    pl.add_argument(
        "--status", choices=["pending", "done", "all"], default="pending")
    pl.add_argument(
        "--sort", choices=["id", "due", "priority", "created"], default="id")
    pl.add_argument("--desc", action="store_true", help="Sort descending")
    pl.set_defaults(func=list_cmd)

    # done/pending
    pd = sub.add_parser("done", help="Mark a task done")
    pd.add_argument("id", type=int)
    pd.set_defaults(func=lambda a: set_status(a.id, "done"))

    pp = sub.add_parser("pending", help="Mark a task pending")
    pp.add_argument("id", type=int)
    pp.set_defaults(func=lambda a: set_status(a.id, "pending"))

    # remove
    pr = sub.add_parser("remove", help="Remove a task by id")
    pr.add_argument("id", type=int)
    pr.set_defaults(func=remove_cmd)

    # edit
    pe = sub.add_parser("edit", help="Edit a task by id")
    pe.add_argument("id", type=int)
    pe.add_argument("--title")
    pe.add_argument("--due")
    pe.add_argument("--priority", choices=["low", "medium", "high"])
    pe.add_argument("--tags", help="Comma-separated tags")
    pe.set_defaults(func=edit_cmd)

    # clear
    pc = sub.add_parser("clear", help="Clear tasks by status")
    pc.add_argument(
        "--status", choices=["pending", "done", "all"], default="pending")
    pc.set_defaults(func=clear_cmd)

    # export/import
    pex = sub.add_parser("export", help="Export tasks to JSON file")
    pex.add_argument("file")
    pex.set_defaults(func=export_cmd)

    pim = sub.add_parser("import", help="Import tasks from JSON file")
    pim.add_argument("file")
    pim.set_defaults(func=import_cmd)

    return p


def main():
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
