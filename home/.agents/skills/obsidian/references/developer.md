# Developer Tools

These commands are for Obsidian plugin developers and advanced debugging.

## devtools - Toggle Electron dev tools

```bash
obsidian devtools
```

## eval - Execute JavaScript and return result

```bash
obsidian eval code=<javascript>
```

| Parameter | Description |
|-----------|-------------|
| `code=<javascript>` | JavaScript code to execute (**required**) |

Executes in the Obsidian renderer process. Has access to the `app` object and all Obsidian APIs.

## dev:debug - Attach/detach Chrome DevTools Protocol debugger

```bash
obsidian dev:debug [on] [off]
```

## dev:cdp - Run a Chrome DevTools Protocol command

```bash
obsidian dev:cdp method=<CDP.method> [params=<json>]
```

| Parameter | Description |
|-----------|-------------|
| `method=<CDP.method>` | CDP method to call (**required**) |
| `params=<json>` | Method parameters as JSON |

## dev:console - Show captured console messages

```bash
obsidian dev:console [clear] [limit=<n>] [level=log|warn|error|info|debug]
```

| Parameter | Description |
|-----------|-------------|
| `clear` | Clear the console buffer |
| `limit=<n>` | Max messages to show (default: 50) |
| `level=log\|warn\|error\|info\|debug` | Filter by log level |

## dev:errors - Show captured errors

```bash
obsidian dev:errors [clear]
```

## dev:dom - Query DOM elements

```bash
obsidian dev:dom selector=<css> [total] [text] [inner] [all] [attr=<name>] [css=<prop>]
```

| Parameter | Description |
|-----------|-------------|
| `selector=<css>` | CSS selector (**required**) |
| `total` | Return element count |
| `text` | Return text content |
| `inner` | Return innerHTML instead of outerHTML |
| `all` | Return all matches instead of first |
| `attr=<name>` | Get attribute value |
| `css=<prop>` | Get CSS property value |

## dev:css - Inspect CSS with source locations

```bash
obsidian dev:css selector=<css> [prop=<name>]
```

| Parameter | Description |
|-----------|-------------|
| `selector=<css>` | CSS selector (**required**) |
| `prop=<name>` | Filter by property name |

## dev:screenshot - Take a screenshot

```bash
obsidian dev:screenshot [path=<filename>]
```

| Parameter | Description |
|-----------|-------------|
| `path=<filename>` | Output file path |

## dev:mobile - Toggle mobile emulation

```bash
obsidian dev:mobile [on] [off]
```
