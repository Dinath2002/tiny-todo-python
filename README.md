# Tiny To‑Do (Python CLI)

A clean, single‑file to‑do list you can run from the terminal. Tasks are saved to a local JSON file so you can quit and come back later.

> No external libraries, just the Python standard library.

## Features
- Add tasks with optional `--due` date, `--priority`, and `--tags`
- List tasks with filters and sorting
- Mark tasks as done or pending
- Edit, remove, clear
- Export/Import JSON
- Pretty table output

## Quick Start
```bash
# Run directly
python todo.py --help

# Add a task
python todo.py add "Buy milk" --due 2025-10-10 --priority high --tags groceries,errands

# List (pending only)
python todo.py list --status pending

# Mark as done (by ID shown in list)
python todo.py done 3

# Edit
python todo.py edit 3 --title "Buy milk and eggs" --priority medium

# Remove
python todo.py remove 3

# Export/Import
python todo.py export backup.json
python todo.py import backup.json
```

## File Structure
```
.
├── todo.py         # CLI app (single file)
├── README.md
├── .gitignore
└── tasks.json      # auto-created storage
```

## Arguments Overview
```text
add <title> [--due YYYY-MM-DD] [--priority low|medium|high] [--tags tag1,tag2]
list [--status pending|done|all] [--sort id|due|priority|created] [--desc]
done <id>
pending <id>
remove <id>
edit <id> [--title TEXT] [--due YYYY-MM-DD] [--priority low|medium|high] [--tags tag1,tag2]
clear [--status pending|done|all]  # default: pending
export <file>
import <file>
```

## Notes
- Dates must be `YYYY-MM-DD`. Overdue tasks are highlighted.
- Storage lives in `tasks.json` next to the script. You can move it anywhere.
- Safe to commit the code; `.gitignore` excludes your personal `tasks.json`.

## License
MIT
