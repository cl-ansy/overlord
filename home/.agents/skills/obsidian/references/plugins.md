# Plugins

## plugins - List installed plugins

```bash
obsidian plugins [filter=core|community] [versions] [format=json|tsv|csv]
```

| Parameter | Description |
|-----------|-------------|
| `filter=core\|community` | Filter by plugin type |
| `versions` | Include version numbers |
| `format=json\|tsv\|csv` | Output format (default: tsv) |

## plugins:enabled - List enabled plugins

```bash
obsidian plugins:enabled [filter=core|community] [versions] [format=json|tsv|csv]
```

Same parameters as `plugins`.

## plugins:restrict - Toggle or check restricted mode

```bash
obsidian plugins:restrict [on] [off]
```

| Parameter | Description |
|-----------|-------------|
| `on` | Enable restricted mode (disables community plugins) |
| `off` | Disable restricted mode |

Without flags, shows current restricted mode status.

## plugin - Get plugin info

```bash
obsidian plugin id=<plugin-id>
```

## plugin:enable - Enable a plugin

```bash
obsidian plugin:enable id=<id> [filter=core|community]
```

## plugin:disable - Disable a plugin

```bash
obsidian plugin:disable id=<id> [filter=core|community]
```

## plugin:install - Install a community plugin

```bash
obsidian plugin:install id=<id> [enable]
```

| Parameter | Description |
|-----------|-------------|
| `id=<id>` | Plugin ID (**required**) |
| `enable` | Enable the plugin after installing |

## plugin:uninstall - Uninstall a community plugin

```bash
obsidian plugin:uninstall id=<id>
```

## plugin:reload - Reload a plugin (for developers)

```bash
obsidian plugin:reload id=<id>
```
