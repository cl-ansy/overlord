---
name: obsidian
description: >-
  Interact with Obsidian vaults from the terminal using the Obsidian CLI.
  Use when the user asks to create, read, search, organize, or manage notes,
  tasks, properties, tags, bookmarks, daily notes, templates, plugins, themes,
  sync, or any other Obsidian vault operation from the command line.

  Common scenarios:
  - creating, reading, appending, or prepending content to notes
  - searching vault contents
  - managing daily notes
  - working with tasks, tags, properties, and bookmarks
  - managing plugins and themes
  - querying bases
  - checking sync status or vault info
  - file history and version diffs
---

# Obsidian CLI

Control Obsidian from the terminal. The Obsidian app must be running for commands to work.

## Prerequisites

At the start of every obsidian skill invocation, run `which obsidian` to verify the CLI is installed. If the command is not found, tell the user that `obsidian-cli` must be installed and on their PATH, then stop.

## Vault Selection

After confirming the CLI is available, you must know which vault to target:

1. Run `obsidian vaults` to list available vaults.
2. If there is only one vault, use it automatically.
3. If there are multiple vaults, ask the user which vault to use (using AskUserQuestion with the vault names as options).
4. Include `vault="<chosen vault>"` on every command for the rest of the session.

## Syntax

```bash
obsidian <command> vault="<vault name>" [parameters] [flags]
```

- **Parameters**: `key=value` (quote values with spaces: `name="My Note"`)
- **Flags**: boolean switches, just include the name (e.g., `open`, `overwrite`)
- **File resolution**: `file=<name>` resolves like wikilinks; `path=<path>` requires exact vault-root-relative path
- **Clipboard**: append `--copy` to any command to copy output to clipboard
- **Newlines**: use `\n` for newline, `\t` for tab in content values
- Most commands default to the **active file** when `file`/`path` is omitted

## Interactive Mode (TUI)

Run `obsidian` with no arguments to enter interactive mode with autocomplete, command history, and `Ctrl+R` reverse search.

## Command Reference

Refer to the reference files for detailed command documentation organized by category:

- [files-and-folders.md](references/files-and-folders.md) - Create, read, write, move, rename, delete files and folders
- [daily-notes.md](references/daily-notes.md) - Daily note operations
- [search.md](references/search.md) - Search vault contents
- [tasks.md](references/tasks.md) - Task management
- [properties-and-tags.md](references/properties-and-tags.md) - Properties, tags, and aliases
- [links-and-graph.md](references/links-and-graph.md) - Backlinks, outgoing links, orphans, dead ends, unresolved links
- [bookmarks.md](references/bookmarks.md) - Bookmark management
- [templates.md](references/templates.md) - Template operations
- [plugins.md](references/plugins.md) - Plugin management
- [themes-and-snippets.md](references/themes-and-snippets.md) - Themes and CSS snippets
- [sync-and-history.md](references/sync-and-history.md) - Sync control and file history/versions
- [bases.md](references/bases.md) - Base file queries
- [vault-and-workspace.md](references/vault-and-workspace.md) - Vault info, workspace, tabs, commands, hotkeys
- [developer.md](references/developer.md) - Developer/debugging tools

## Workflow Guidelines

1. **Always include `vault="<vault name>"`** on every command (determined via vault selection step above).
2. **Prefer `path=` over `file=`** when you know the exact path, to avoid ambiguity.
3. **Use `format=json`** when you need to parse output programmatically.
4. **Chain operations** by running multiple `obsidian` commands sequentially.
5. **Check before destructive actions**: use `obsidian read vault="<vault>" path=<path>` before overwriting or deleting.

## Troubleshooting

| Symptom | Likely Cause | Fix |
|---------|-------------|-----|
| `connection refused` or command hangs | Obsidian app is not running | Launch Obsidian before running CLI commands |
| `vault not found` | Typo in vault name, or vault was moved/removed | Run `obsidian vaults` to list available vaults and verify the name |
| `file not found` when using `file=` | Wikilink resolution failed, or the note does not exist | Switch to `path=` with the exact vault-relative path, or verify the note name with `obsidian search` |
| `file is locked` or write fails intermittently | Sync in progress or another process has the file open | Wait for sync to finish (`obsidian sync:status`), then retry |

## Common Patterns

### Quick note capture
```bash
obsidian create vault="<vault>" name="Meeting Notes" content="# Meeting Notes\n\n- Topic 1\n- Topic 2" open
```

### Append to daily note
```bash
obsidian daily:append vault="<vault>" content="- [ ] New task from terminal"
```

### Search and read
```bash
obsidian search vault="<vault>" query="project plan" limit=5
obsidian read vault="<vault>" file="Project Plan"
```

### Property management
```bash
obsidian property:set vault="<vault>" name="status" value="in-progress" file="My Note"
obsidian property:read vault="<vault>" name="status" file="My Note"
```

### Task overview
```bash
obsidian tasks vault="<vault>" todo              # incomplete tasks
obsidian tasks vault="<vault>" done              # completed tasks
obsidian tasks vault="<vault>" daily             # tasks from daily note
obsidian task vault="<vault>" path="note.md" line=5 toggle   # toggle a task
```

### Bulk operations with shell
```bash
# Tag all files in a folder with a property
obsidian files vault="<vault>" folder="Projects" ext=md format=json | jq -r '.[]' | while IFS= read -r file; do
  obsidian property:set vault="<vault>" name="area" value="projects" path="$file"
done
```
