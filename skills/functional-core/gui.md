# Programs with a screen

## Screens

- The session is the `core` value the controller holds. State that changes what the app does lives
  in it. A widget keeps only what the toolkit owns: scroll position, focus, geometry.
- The view model is a frozen value that says what to show, in screen terms. `show(session)` in
  `core` computes it.
- A display decision that needs screen metrics, such as how much text fits, stays in `ui`. A domain
  decision never does: row text, totals, warning levels and which card shows come from `core`.
- The `ui` draws the view model and reads nothing else from the controller.
- A part of the screen that refreshes on its own, such as a typing preview, a timed status bar or a
  command line's output, has its own view and function. A refresh computes only that part.
- When a view needs a fact from the world, the controller reads it and passes it to `show`.
- Record where the views live in the project's instructions for agents.

## Event loops

A GUI toolkit owns the event loop. The `ui` calls one controller method per input. The method builds
the event and runs three steps:

1. `step(session, event)` returns the new session and the commands.
2. The controller performs the commands.
3. `show(session)` returns the view model, and the `ui` draws it.

- A domain condition in a handler is misplaced.
- A timer tick is input too.
- The controller adds the facts an event needs that the `ui` cannot read, such as the clock.
- A refresh that changes no state skips `step`. The controller reads what the part needs and calls
  that part's view function.
- The controller never imports `ui`, so it is tested without a screen.

## Example: a controller that stays thin

A controller grows when a handler holds the rule and the action together. This handler needs a disk
and a window to test:

```python
def on_typed(self, text: str) -> None:
    if text.strip():
        self.tasks.append(text.strip())
        filesystem.save(self.tasks)
        self.window.refresh(self.tasks)
```

The rule moves to `step`. What to display moves to `show`. One handler serves every event.

```python
# app/core/session.py
from dataclasses import dataclass, replace

@dataclass(frozen=True)
class Session:
    tasks: tuple[str, ...] = ()
    notice: str = ""  # shown under the list

@dataclass(frozen=True)
class Typed:  # event: a task was typed
    text: str

@dataclass(frozen=True)
class Shared:  # event: the user asked to send a task to the team
    task: str

@dataclass(frozen=True)
class Sent:  # event: the answer to a Send, with the reason if the team service refused
    task: str
    refusal: str

@dataclass(frozen=True)
class Save:  # command
    tasks: tuple[str, ...]

@dataclass(frozen=True)
class Send:  # command: answers with Sent
    task: str

type Event = Typed | Shared | Sent
type Command = Save | Send

def step(session: Session, event: Event) -> tuple[Session, tuple[Command, ...]]:
    match event:
        case Typed(text) if not text.strip():
            return session, ()
        case Typed(text):
            tasks = (*session.tasks, text.strip())
        case Shared(task):
            return session, (Send(task),)
        case Sent(_, refusal) if refusal:
            return replace(session, notice=f"not sent: {refusal}"), ()
        case Sent(task, _):
            tasks = tuple(kept for kept in session.tasks if kept != task)
    return Session(tasks), (Save(tasks),)

@dataclass(frozen=True)
class View:  # all that the window draws
    rows: tuple[str, ...]
    notice: str

def show(session: Session) -> View:
    rows = tuple(f"{number}. {task}" for number, task in enumerate(session.tasks, 1))
    return View(rows, session.notice)

# app/controller.py
from app import clients, filesystem
from app.core.session import Command, Event, Save, Send, Sent, Session, View, show, step

class Controller:
    def __init__(self, session: Session) -> None:
        self.session = session

    def handle(self, event: Event) -> View:  # the same for every event
        session = self.session
        events = [event]
        while events:
            session, commands = step(session, events.pop(0))
            for command in commands:
                events += perform(command)
        self.session = session  # kept only after every command has succeeded
        return show(session)

def perform(command: Command) -> tuple[Event, ...]:
    match command:
        case Save(tasks):
            filesystem.save(tasks)
            return ()
        case Send(task):
            return (Sent(task, clients.send(task)),)
```

The `ui` draws the `View` that `handle` returns. A larger app gives each input a method that calls
`handle`.
