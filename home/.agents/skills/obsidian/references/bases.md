# Bases

Bases are structured data files in Obsidian (similar to databases/spreadsheets).

## bases - List all base files in vault

```bash
obsidian bases
```

## base:views - List views in a base file

```bash
obsidian base:views
```

Uses the active file. Open the base file first or use `base:query` with a file/path.

## base:query - Query a base and return results

```bash
obsidian base:query [file=<name>] [path=<path>] [view=<name>] [format=json|csv|tsv|md|paths]
```

| Parameter | Description |
|-----------|-------------|
| `file=<name>` | Base file name |
| `path=<path>` | Base file path |
| `view=<name>` | View name to query (uses default view if omitted) |
| `format=json\|csv\|tsv\|md\|paths` | Output format (default: json) |

## base:create - Create a new item in a base

```bash
obsidian base:create [file=<name>] [path=<path>] [view=<name>] [name=<name>] [content=<text>] [open] [newtab]
```

| Parameter | Description |
|-----------|-------------|
| `file=<name>` | Base file name |
| `path=<path>` | Base file path |
| `view=<name>` | View name |
| `name=<name>` | New item/file name |
| `content=<text>` | Initial content |
| `open` | Open the created file |
| `newtab` | Open in a new tab |
