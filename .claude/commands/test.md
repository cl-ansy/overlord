Write unit tests for: $ARGUMENTS

Rules:
- **Test behavior, not implementation** — test what the code does, not how it does it
- **Do not modify source files** — only create or update test files
- **Colocate test files** — `foo.ts` → `foo.test.ts` in the same directory
- **Use the existing test framework** — match whatever is already in the project (Jest, Vitest, etc.)

Structure each test as arrange → act → assert. One assertion focus per test — if a description needs "and", split the test.

Cover:
1. **Happy path** — expected inputs produce expected outputs
2. **Edge cases** — empty input, zero, null/undefined, boundary values
3. **Error cases** — invalid input, thrown errors, rejected promises
4. **Type contracts** — if the function has overloads or union inputs, cover each branch

What to mock:
- External I/O: network calls, database queries, file system
- Time: `Date.now()`, `setTimeout`, `setInterval`
- Randomness: `Math.random()`, `crypto.randomUUID()`

What not to mock:
- Pure functions and your own business logic
- Types and interfaces

After writing tests:
- Run them and confirm they pass
- If any fail, fix the test or note a bug in the source — do not silently skip
- Report: how many tests written, what cases are covered, anything not covered and why
