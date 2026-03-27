# Files and Folders

## create - Create a new file

```bash
obsidian create vault="<vault>" name=<name> [path=<path>] [content=<text>] [template=<name>] [overwrite] [open] [newtab]
```

| Parameter | Description |
|-----------|-------------|
| `name=<name>` | File name |
| `path=<path>` | File path (vault-root-relative) |
| `content=<text>` | Initial content (use `\n` for newlines) |
| `template=<name>` | Template to use for initial content |
| `overwrite` | Overwrite if file already exists |
| `open` | Open file in Obsidian after creating |
| `newtab` | Open in a new tab |

## read - Read file contents

```bash
obsidian read vault="<vault>" [file=<name>] [path=<path>]
```

Defaults to active file if no file/path specified.

## append - Append content to a file

```bash
obsidian append vault="<vault>" content=<text> [file=<name>] [path=<path>] [inline]
```

| Parameter | Description |
|-----------|-------------|
| `content=<text>` | Content to append (**required**) |
| `file=<name>` | Target file name |
| `path=<path>` | Target file path |
| `inline` | Append without leading newline |

## prepend - Prepend content to a file

```bash
obsidian prepend vault="<vault>" content=<text> [file=<name>] [path=<path>] [inline]
```

Same parameters as `append`, but inserts at the beginning of the file (after frontmatter).

## open - Open a file in Obsidian

```bash
obsidian open vault="<vault>" [file=<name>] [path=<path>] [newtab]
```

## file - Show file info

```bash
obsidian file vault="<vault>" [file=<name>] [path=<path>]
```

## files - List files in the vault

```bash
obsidian files vault="<vault>" [folder=<path>] [ext=<extension>] [total]
```

| Parameter | Description |
|-----------|-------------|
| `folder=<path>` | Filter by folder |
| `ext=<extension>` | Filter by file extension (e.g., `md`, `png`) |
| `total` | Return file count only |

## move - Move or rename a file

```bash
obsidian move vault="<vault>" to=<path> [file=<name>] [path=<path>]
```

| Parameter | Description |
|-----------|-------------|
| `to=<path>` | Destination folder or full path (**required**) |
| `file=<name>` | Source file name |
| `path=<path>` | Source file path |

## rename - Rename a file

```bash
obsidian rename vault="<vault>" name=<name> [file=<name>] [path=<path>]
```

| Parameter | Description |
|-----------|-------------|
| `name=<name>` | New file name (**required**) |

## delete - Delete a file

```bash
obsidian delete vault="<vault>" [file=<name>] [path=<path>] [permanent]
```

| Parameter | Description |
|-----------|-------------|
| `permanent` | Skip trash, delete permanently |

## folder - Show folder info

```bash
obsidian folder vault="<vault>" path=<path> [info=files|folders|size]
```

| Parameter | Description |
|-----------|-------------|
| `path=<path>` | Folder path (**required**) |
| `info=files\|folders\|size` | Return specific info only |

## folders - List folders in the vault

```bash
obsidian folders vault="<vault>" [folder=<path>] [total]
```

| Parameter | Description |
|-----------|-------------|
| `folder=<path>` | Filter by parent folder |
| `total` | Return folder count only |

## outline - Show headings for a file

```bash
obsidian outline vault="<vault>" [file=<name>] [path=<path>] [format=tree|md|json] [total]
```

## wordcount - Count words and characters

```bash
obsidian wordcount vault="<vault>" [file=<name>] [path=<path>] [words] [characters]
```

| Parameter | Description |
|-----------|-------------|
| `words` | Return word count only |
| `characters` | Return character count only |
