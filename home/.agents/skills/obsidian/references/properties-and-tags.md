# Properties, Tags, and Aliases

## properties - List properties in the vault

```bash
obsidian properties vault="<vault>" [file=<name>] [path=<path>] [name=<name>] [total] [sort=count] [counts] [format=yaml|json|tsv] [active]
```

| Parameter | Description |
|-----------|-------------|
| `file=<name>` | Show properties for a specific file |
| `path=<path>` | Show properties for a specific path |
| `name=<name>` | Get count for a specific property name |
| `total` | Return property count only |
| `sort=count` | Sort by occurrence count (default: name) |
| `counts` | Include occurrence counts |
| `format=yaml\|json\|tsv` | Output format (default: yaml) |
| `active` | Show properties for the active file |

## property:set - Set a property on a file

```bash
obsidian property:set vault="<vault>" name=<name> value=<value> [type=text|list|number|checkbox|date|datetime] [file=<name>] [path=<path>]
```

| Parameter | Description |
|-----------|-------------|
| `name=<name>` | Property name (**required**) |
| `value=<value>` | Property value (**required**) |
| `type=text\|list\|number\|checkbox\|date\|datetime` | Property type |
| `file=<name>` | Target file |
| `path=<path>` | Target file path |

## property:read - Read a property value

```bash
obsidian property:read vault="<vault>" name=<name> [file=<name>] [path=<path>]
```

## property:remove - Remove a property from a file

```bash
obsidian property:remove vault="<vault>" name=<name> [file=<name>] [path=<path>]
```

## tags - List tags in the vault

```bash
obsidian tags [file=<name>] [path=<path>] [total] [counts] [sort=count] [format=json|tsv|csv] [active]
```

| Parameter | Description |
|-----------|-------------|
| `file=<name>` | Filter by file |
| `path=<path>` | Filter by path |
| `total` | Return tag count only |
| `counts` | Include tag occurrence counts |
| `sort=count` | Sort by count (default: name) |
| `format=json\|tsv\|csv` | Output format (default: tsv) |
| `active` | Show tags for the active file |

## tag - Get tag info

```bash
obsidian tag name=<tag> [total] [verbose]
```

| Parameter | Description |
|-----------|-------------|
| `name=<tag>` | Tag name (**required**) |
| `total` | Return occurrence count only |
| `verbose` | Include file list and count |

## aliases - List aliases

```bash
obsidian aliases [file=<name>] [path=<path>] [total] [verbose] [active]
```

| Parameter | Description |
|-----------|-------------|
| `file=<name>` | Filter by file |
| `path=<path>` | Filter by path |
| `total` | Return alias count only |
| `verbose` | Include file paths |
| `active` | Show aliases for the active file |
