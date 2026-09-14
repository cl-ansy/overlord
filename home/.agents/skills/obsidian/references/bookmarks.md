# Bookmarks

## bookmark - Add a bookmark

```bash
obsidian bookmark [file=<path>] [subpath=<subpath>] [folder=<path>] [search=<query>] [url=<url>] [title=<title>]
```

| Parameter | Description |
|-----------|-------------|
| `file=<path>` | File to bookmark |
| `subpath=<subpath>` | Subpath (heading or block) within the file |
| `folder=<path>` | Folder to bookmark |
| `search=<query>` | Search query to bookmark |
| `url=<url>` | URL to bookmark |
| `title=<title>` | Bookmark title |

You can bookmark files, folders, searches, or URLs. Use `subpath` to bookmark a specific heading or block within a file (e.g., `subpath="#Section Name"`).

## bookmarks - List bookmarks

```bash
obsidian bookmarks [total] [verbose] [format=json|tsv|csv]
```

| Parameter | Description |
|-----------|-------------|
| `total` | Return bookmark count only |
| `verbose` | Include bookmark types |
| `format=json\|tsv\|csv` | Output format (default: tsv) |
