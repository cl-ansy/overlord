# Templates

## templates - List available templates

```bash
obsidian templates [total]
```

| Parameter | Description |
|-----------|-------------|
| `total` | Return template count only |

## template:read - Read template content

```bash
obsidian template:read name=<template> [resolve] [title=<title>]
```

| Parameter | Description |
|-----------|-------------|
| `name=<template>` | Template name (**required**) |
| `resolve` | Resolve template variables (e.g., `{{date}}`, `{{title}}`) |
| `title=<title>` | Title value for `{{title}}` variable resolution |

## template:insert - Insert template into active file

```bash
obsidian template:insert name=<template>
```

| Parameter | Description |
|-----------|-------------|
| `name=<template>` | Template name (**required**) |

Inserts the resolved template content at the cursor position in the active file.
