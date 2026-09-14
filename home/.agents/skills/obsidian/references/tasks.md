# Tasks

## tasks - List tasks in the vault

```bash
obsidian tasks vault="<vault>" [file=<name>] [path=<path>] [total] [done] [todo] [status="<char>"] [verbose] [format=json|tsv|csv] [active] [daily]
```

| Parameter | Description |
|-----------|-------------|
| `file=<name>` | Filter by file name |
| `path=<path>` | Filter by file path |
| `total` | Return task count only |
| `done` | Show only completed tasks |
| `todo` | Show only incomplete tasks |
| `status="<char>"` | Filter by status character (e.g., `status="x"`, `status="/"`) |
| `verbose` | Group tasks by file with line numbers |
| `format=json\|tsv\|csv` | Output format (default: text) |
| `active` | Show tasks for the active file |
| `daily` | Show tasks from today's daily note |

## task - Show or update a single task

```bash
obsidian task vault="<vault>" [ref=<path:line>] [file=<name>] [path=<path>] [line=<n>] [toggle] [done] [todo] [daily] [status="<char>"]
```

| Parameter | Description |
|-----------|-------------|
| `ref=<path:line>` | Task reference as `path:lineNumber` |
| `file=<name>` | File containing the task |
| `path=<path>` | File path containing the task |
| `line=<n>` | Line number of the task |
| `toggle` | Toggle task between done/todo |
| `done` | Mark task as done |
| `todo` | Mark task as todo |
| `daily` | Target the daily note |
| `status="<char>"` | Set a custom status character |
