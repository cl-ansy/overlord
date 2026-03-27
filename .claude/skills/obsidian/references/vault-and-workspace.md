# Vault, Workspace, Commands, and Hotkeys

## Vault

### vault - Show vault info

```bash
obsidian vault [info=name|path|files|folders|size]
```

| Parameter | Description |
|-----------|-------------|
| `info=name\|path\|files\|folders\|size` | Return specific info only |

### vaults - List known vaults

```bash
obsidian vaults [total] [verbose]
```

| Parameter | Description |
|-----------|-------------|
| `total` | Return vault count only |
| `verbose` | Include vault paths |

### version - Show Obsidian version

```bash
obsidian version
```

### reload - Reload the vault

```bash
obsidian reload
```

### restart - Restart the app

```bash
obsidian restart
```

## Workspace

### workspace - Show workspace tree

```bash
obsidian workspace [ids]
```

| Parameter | Description |
|-----------|-------------|
| `ids` | Include workspace item IDs |

### tabs - List open tabs

```bash
obsidian tabs [ids]
```

### tab:open - Open a new tab

```bash
obsidian tab:open [group=<id>] [file=<path>] [view=<type>]
```

| Parameter | Description |
|-----------|-------------|
| `group=<id>` | Tab group ID |
| `file=<path>` | File to open |
| `view=<type>` | View type to open |

### recents - List recently opened files

```bash
obsidian recents [total]
```

### random - Open a random note

```bash
obsidian random [folder=<path>] [newtab]
```

### random:read - Read a random note

```bash
obsidian random:read [folder=<path>]
```

## Commands and Hotkeys

### commands - List available Obsidian commands

```bash
obsidian commands [filter=<prefix>]
```

| Parameter | Description |
|-----------|-------------|
| `filter=<prefix>` | Filter commands by ID prefix (e.g., `filter=editor`) |

### command - Execute an Obsidian command

```bash
obsidian command id=<command-id>
```

### hotkeys - List hotkeys

```bash
obsidian hotkeys [total] [verbose] [format=json|tsv|csv] [all]
```

| Parameter | Description |
|-----------|-------------|
| `total` | Return hotkey count only |
| `verbose` | Show whether hotkey is custom or default |
| `format=json\|tsv\|csv` | Output format (default: tsv) |
| `all` | Include commands without hotkeys |

### hotkey - Get hotkey for a command

```bash
obsidian hotkey id=<command-id> [verbose]
```

| Parameter | Description |
|-----------|-------------|
| `id=<command-id>` | Command ID (**required**) |
| `verbose` | Show if custom or default |
