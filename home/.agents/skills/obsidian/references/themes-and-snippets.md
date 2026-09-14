# Themes and CSS Snippets

## Themes

### themes - List installed themes

```bash
obsidian themes [versions]
```

| Parameter | Description |
|-----------|-------------|
| `versions` | Include version numbers |

### theme - Show active theme or get info

```bash
obsidian theme [name=<name>]
```

Without `name`, shows the currently active theme. With `name`, shows details about a specific theme.

### theme:set - Set active theme

```bash
obsidian theme:set name=<name>
```

Use an empty name to revert to the default theme.

### theme:install - Install a community theme

```bash
obsidian theme:install name=<name> [enable]
```

| Parameter | Description |
|-----------|-------------|
| `name=<name>` | Theme name (**required**) |
| `enable` | Activate the theme after installing |

### theme:uninstall - Uninstall a theme

```bash
obsidian theme:uninstall name=<name>
```

## CSS Snippets

### snippets - List installed CSS snippets

```bash
obsidian snippets
```

### snippets:enabled - List enabled CSS snippets

```bash
obsidian snippets:enabled
```

### snippet:enable - Enable a CSS snippet

```bash
obsidian snippet:enable name=<name>
```

### snippet:disable - Disable a CSS snippet

```bash
obsidian snippet:disable name=<name>
```
