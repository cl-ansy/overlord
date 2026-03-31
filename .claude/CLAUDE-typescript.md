# TypeScript / JavaScript

Include this in project-level CLAUDE.md files for TypeScript/JS projects.

## Stack

- **Language**: TypeScript / JavaScript
- **Version control**: Git with GitHub PR workflow
- **Formatting**: Prettier defaults unless project config says otherwise
- **Types**: Strict - no `any`, no `as unknown as`, no implicit returns

## Types

- No `any` - use `unknown` + type narrowing instead
- Prefer `const`, narrow types, and strict null checks

## Testing

- Test files colocated with source: `foo.ts` -> `foo.test.ts`

## Async & Concurrency

- Always `await` - no floating promises, ever
- Independent async operations run in parallel: `Promise.all([a(), b()])` not sequential `await`
- Never `.catch(() => {})` - if you catch, log or rethrow with context
- Prefer `async/await` over `.then()` chains
- Mark functions `async` only if they actually `await` something

## Imports & Exports

- Prefer named exports over default exports
- Prefer absolute imports over deep relative paths (`../../../`)
- No barrel files (`index.ts` that re-exports everything) unless the project already uses them
- Group imports: external packages, internal absolute, relative - separated by blank lines

## API Design

- Consistent error response shape across all endpoints
- Never send stack traces to clients - log server-side, return a safe message
- Validate all request input at the boundary (Zod or equivalent) before it touches business logic
- HTTP status codes must be semantically correct - don't return 200 for errors

## Environment & Config

- Never hardcode env vars - always `process.env.VAR_NAME`
- Validate all required env vars at application startup, fail fast with a clear message
- Keep `.env.example` in sync - every new env var gets a commented entry
- Never commit `.env` files
