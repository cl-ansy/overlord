# Sync and File History

## Sync

### sync - Pause or resume sync

```bash
obsidian sync [on] [off]
```

| Parameter | Description |
|-----------|-------------|
| `on` | Resume sync |
| `off` | Pause sync |

### sync:status - Show sync status

```bash
obsidian sync:status
```

### sync:history - List sync version history for a file

```bash
obsidian sync:history [file=<name>] [path=<path>] [total]
```

### sync:read - Read a sync version

```bash
obsidian sync:read version=<n> [file=<name>] [path=<path>]
```

### sync:restore - Restore a sync version

```bash
obsidian sync:restore version=<n> [file=<name>] [path=<path>]
```

### sync:open - Open sync history in Obsidian

```bash
obsidian sync:open [file=<name>] [path=<path>]
```

### sync:deleted - List deleted files in sync

```bash
obsidian sync:deleted [total]
```

## File History (Local)

### history - List file history versions

```bash
obsidian history [file=<name>] [path=<path>]
```

### history:list - List files with history

```bash
obsidian history:list
```

### history:read - Read a file history version

```bash
obsidian history:read [file=<name>] [path=<path>] [version=<n>]
```

| Parameter | Description |
|-----------|-------------|
| `version=<n>` | Version number (default: 1, most recent) |

### history:restore - Restore a file history version

```bash
obsidian history:restore version=<n> [file=<name>] [path=<path>]
```

### history:open - Open file recovery view

```bash
obsidian history:open [file=<name>] [path=<path>]
```

## Diff

### diff - List or diff local/sync versions

```bash
obsidian diff [file=<name>] [path=<path>] [from=<n>] [to=<n>] [filter=local|sync]
```

| Parameter | Description |
|-----------|-------------|
| `from=<n>` | Version number to diff from |
| `to=<n>` | Version number to diff to |
| `filter=local\|sync` | Filter by version source |
