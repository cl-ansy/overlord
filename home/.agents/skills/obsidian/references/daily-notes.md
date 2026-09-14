# Daily Notes

## daily - Open today's daily note

```bash
obsidian daily vault="<vault>" [paneType=tab|split|window]
```

Creates the daily note if it doesn't exist.

## daily:path - Get daily note file path

```bash
obsidian daily:path vault="<vault>"
```

Returns the vault-relative path to today's daily note.

## daily:read - Read daily note contents

```bash
obsidian daily:read vault="<vault>"
```

## daily:append - Append content to daily note

```bash
obsidian daily:append vault="<vault>" content=<text> [inline] [open] [paneType=tab|split|window]
```

| Parameter | Description |
|-----------|-------------|
| `content=<text>` | Content to append (**required**) |
| `inline` | Append without leading newline |
| `open` | Open daily note after appending |
| `paneType=tab\|split\|window` | How to open the pane |

## daily:prepend - Prepend content to daily note

```bash
obsidian daily:prepend vault="<vault>" content=<text> [inline] [open] [paneType=tab|split|window]
```

Same parameters as `daily:append`, but inserts at the beginning (after frontmatter).
