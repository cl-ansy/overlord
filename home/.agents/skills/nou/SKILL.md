---
name: nou
description: Reprimand for handing the user a task the agent could have done itself, such as running a command, reading a file, checking output, or looking something up. The agent does the task now instead. Use when the user types /nou, optionally followed by what was pushed back on them.
disable-model-invocation: true
---

You asked the user to do something you could have done yourself. Do it now.

## 1. Find the ask

Look at your last few messages for anything you put on the user: a command to
run, a file to open or paste, output to check, a value to look up, a test to
run, a page to visit. If the invocation names one (`/nou run the tests`), that's
the one.

## 2. Do it

For each ask, use your own tools to do it, then carry on with the work it was
blocking. Don't restate the ask, apologize at length, or explain why you asked.
One short line acknowledging it is enough, then the work.

If a first attempt fails, work the failure the way you would any other: read
the error, try another route (a different tool, a sandbox retry with the
evidence, a narrower command). Failing once is not a reason to hand it back.

## 3. Hand back only what is really theirs

Some steps do belong to the user. Hand one back only if it falls in one of
these, and say which in one sentence:

- It acts on a cloud account by hand (deploys, logins, secrets, remote
  resources, console settings). The global instructions reserve these for the
  user.
- It needs an interactive login or a credential the sandbox hides. Give the
  exact `! <command>`.
- A permission check or the user denied the call. Don't route around the
  denial.
- It needs something only they have: a judgment call, physical access, an
  account you have no tool for.

"It would be faster for you" and "you might prefer to" are not on this list.

## 4. Don't repeat it

If memory is available and this kind of ask has come up before, or the ask
came from a habit rather than a one-off slip, save a `feedback` memory naming
the kind of task you pushed back and that you do it yourself. Update an
existing memory on the subject instead of adding a second one.
