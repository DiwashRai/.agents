---
name: functional-core
description:
  "Use when writing, restructuring or reviewing how a program is laid out: where decisions, I/O and
  state go, and what files are called. Functional core, imperative shell. Covers programs with a
  screen and command-line tools."
---

# Functional core

Put decisions in pure code and group files by their distance from the outside world.

## The ideas

- **Pure and effectful.** A pure function only returns a value, and the value depends only on its
  arguments. An effectful function touches the world: files, the network, the clock, randomness, the
  environment, processes, logging, the screen. Test a pure function by calling it with values. An
  effectful one needs the world or a stand-in.
- **Core and shell.** The core is the pure code and makes the decisions. The shell touches the
  world: it reads, calls the core and carries out what the core decided. It decides little, so it
  has little to test.
- **Decisions as data.** A core function does not act. It returns a command, a value that describes
  the action, and the shell performs it. A test can then check what the program would do without
  doing it.
- **Injecting is still I/O.** Calling a client, a callback or an object handed in is still I/O. A
  parameter, an attribute or a lazy iterator only hides it.
- **Parse, don't validate.** Check data from outside once, where it enters. Turn it into a type that
  holds only valid values. Later code trusts the type.
- **No shared mutable state.** Values are immutable. A function returns a new value instead of
  changing one it was given. No module-level name changes while the program runs. A table nothing
  writes to is a constant and needs no read-only wrapper. Loggers, caches of outside calls and
  operating system handles are I/O and live in shell modules.
- **Facts from the world.** Some decisions need a fact from the world, such as the clock, the time
  zone or the state of a file. The shell reads it and the core decides. Pass in a fact every path
  needs. Ask for any other with a command.
- **Logs as values.** The core does not log. It returns what happened as values, and the shell
  writes them.

## The layout

Three kinds of top-level name. Each starts as a file and becomes a folder when it grows.

- **`core`** is pure: the model, the domain rules, parsers of formats the project owns, and general
  helpers. For an owned format, the shell reads the bytes and `core` turns them into types and back.
  A type that a shell module returns gets a `core` module of its own, so the shell module imports no
  deciding code.
- **`controller`** joins `core` to the outside. It takes an event, asks `core` what to do and
  performs what comes back. It holds no domain rule. A program that runs once needs none: its entry
  point does the joining.
- **Shell modules** talk to the outside and decide little. Name each after one outside thing:
  `database`, `ui`, `win32`. No module mixes unrelated kinds of I/O, so a change to one outside
  thing stays in one place.

The shell is everything except `core`. An entry point builds the pieces and starts them.

| Kind                                               | May import                               |
| -------------------------------------------------- | ---------------------------------------- |
| `core`                                             | pure code only                           |
| `controller`                                       | `core` and the shell modules that go out |
| Shell module that goes out (`database`, `clients`) | `core`                                   |
| Shell module that brings input in (`ui`, `api`)    | `core` and `controller`                  |

A shell module imports another only where the project's configuration lists it.

Record in the project's instructions for agents where new code goes: where `core` and `step` live,
and that the controller only performs.

## Step functions

When each result decides what to do next, write the core as a step function. `step(state, event)`
returns the new state and the commands, and the controller performs them. A command's result comes
back as an event for `step`. The controller keeps the new state only after its commands succeed, so
a failed write leaves memory matching what was saved.

A crawler cannot know at the start which pages it will fetch. The links on each page decide.

```text
app/
├── __main__.py    entry point
├── clients.py     fetch(url) returns a Page: HTTP, and finding the links in the HTML
├── controller.py  performs each Get and feeds the Page back
└── core/
    ├── page.py    Page, the type clients returns
    └── crawl.py   Get and step
```

```python
# app/core/page.py
from dataclasses import dataclass

@dataclass(frozen=True)
class Page:  # event: a fetched page and the links on it
    url: str
    links: tuple[str, ...]

# app/core/crawl.py
from dataclasses import dataclass
from app.core.page import Page

@dataclass(frozen=True)
class Get:  # command: fetch one page, answered with a Page
    url: str

def step(seen: frozenset[str], page: Page) -> tuple[frozenset[str], tuple[Get, ...]]:
    new = frozenset(page.links) - seen
    return seen | new, tuple(Get(url) for url in sorted(new))

# app/controller.py
from collections import deque
from app import clients
from app.core.crawl import Get, step

def crawl(start: str) -> frozenset[str]:
    seen, queue = frozenset({start}), deque([Get(start)])
    while queue:
        seen, commands = step(seen, clients.fetch(queue.popleft().url))
        queue.extend(commands)
    return seen
```

A new rule goes in `step`, never in the controller. Its test is one call with values:
`step(frozenset({"a"}), Page("a", ("a", "b")))`.

## Default names

Guidance, not a check.

| Name         | Holds                                                           |
| ------------ | --------------------------------------------------------------- |
| `core`       | the pure part                                                   |
| `controller` | what joins `core` to the outside                                |
| `io`         | all the I/O of a small project, until it holds unrelated things |
| `ui`         | screens and widgets                                             |
| `cli`        | the command line                                                |
| `api`        | callers coming in                                               |
| `clients`    | other services, going out                                       |
| `database`   | a database                                                      |
| `filesystem` | files and folders                                               |
| `networking` | sockets and protocols written in the project                    |
| `transport`  | what moves bytes inside a networking library                    |
| `system`     | operating system calls                                          |
| `config`     | reading configuration                                           |

- A name the project already uses stays. So does the name an outside thing already has, such as
  `win32`.
- Catch-all file names do not stay: `utils`, `helpers`, `common`, `services`, `managers`. Move their
  contents to the modules that use them or to files named after their subjects. A folder of such
  files may be called `utils`.
- A helper sits in a `core` file named after its subject, such as `text` or `intervals`. Domain code
  imports helpers, never the reverse. Prefer the standard library or an installed package to a new
  helper.

## Pages

| Situation                     | Page     |
| ----------------------------- | -------- |
| A program with a screen       | `gui.md` |
| A command-line tool or script | `cli.md` |
