# Links and Graph

## backlinks - List backlinks to a file

```bash
obsidian backlinks [file=<name>] [path=<path>] [counts] [total] [format=json|tsv|csv]
```

| Parameter | Description |
|-----------|-------------|
| `file=<name>` | Target file name |
| `path=<path>` | Target file path |
| `counts` | Include link counts per file |
| `total` | Return backlink count only |
| `format=json\|tsv\|csv` | Output format (default: tsv) |

## links - List outgoing links from a file

```bash
obsidian links [file=<name>] [path=<path>] [total]
```

| Parameter | Description |
|-----------|-------------|
| `total` | Return link count only |

## orphans - List files with no incoming links

```bash
obsidian orphans [total] [all]
```

| Parameter | Description |
|-----------|-------------|
| `total` | Return orphan count only |
| `all` | Include non-markdown files |

## deadends - List files with no outgoing links

```bash
obsidian deadends [total] [all]
```

| Parameter | Description |
|-----------|-------------|
| `total` | Return dead-end count only |
| `all` | Include non-markdown files |

## unresolved - List unresolved links in vault

```bash
obsidian unresolved [total] [counts] [verbose] [format=json|tsv|csv]
```

| Parameter | Description |
|-----------|-------------|
| `total` | Return unresolved link count only |
| `counts` | Include link counts |
| `verbose` | Include source files |
| `format=json\|tsv\|csv` | Output format (default: tsv) |
