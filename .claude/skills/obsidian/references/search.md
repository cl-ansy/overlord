# Search

## search - Search vault for text

```bash
obsidian search vault="<vault>" query=<text> [path=<folder>] [limit=<n>] [total] [case] [format=text|json]
```

| Parameter | Description |
|-----------|-------------|
| `query=<text>` | Search query (**required**) |
| `path=<folder>` | Limit search to a folder |
| `limit=<n>` | Maximum number of files to return |
| `total` | Return match count only |
| `case` | Case-sensitive search |
| `format=text\|json` | Output format (default: text) |

## search:context - Search with matching line context

```bash
obsidian search:context vault="<vault>" query=<text> [path=<folder>] [limit=<n>] [case] [format=text|json]
```

Same parameters as `search`, but includes the matching lines in the output. Useful for understanding matches without opening files.

## search:open - Open search view in Obsidian

```bash
obsidian search:open vault="<vault>" [query=<text>]
```

Opens the Obsidian search pane, optionally pre-filled with a query.
