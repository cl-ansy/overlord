# TypeScript / JavaScript

Import from a project-level AGENTS.md or CLAUDE.md: `@~/.agents/AGENTS-typescript.md`. For shared repos paste the content instead, since teammates won't have this path.

Mechanical rules (no `any`, no floating promises, no empty catch, `async` only when awaiting, import ordering) belong in ESLint, not here. Run the project's lint and typecheck before calling work done.

## Types

- Prefer `unknown` plus narrowing over `any` or `as unknown as` casts
- Narrow at the boundary once, then pass typed values inward

## Async

- Independent async operations run in parallel: `Promise.all([a(), b()])` not sequential `await`
- If you catch, log or rethrow with context. Never swallow

## Modules

- Named exports over default exports
- No barrel files unless the project already uses them
- Prefer absolute imports over deep relative paths

## Testing

- Test files colocated with source: `foo.ts` -> `foo.test.ts`

## API Design

- One error response shape across all endpoints
- Validate request input at the boundary (Zod or equivalent) before it reaches business logic
- Never send stack traces to clients
- Status codes must match the outcome. No 200 for errors

## Environment

- Validate required env vars at startup and fail fast with a clear message
- Every new env var gets a commented entry in `.env.example`
