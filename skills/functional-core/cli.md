# Command-line tools and scripts

The entry point reads, calls `core` and writes. One `io` module holds all the I/O until it holds two
unrelated things.

```text
tally/
├── __init__.py
├── __main__.py  entry point: python -m tally expenses.csv
├── core.py      parses, totals and renders
└── io.py        reads the file
```

```python
# tally/core.py
from dataclasses import dataclass
from decimal import Decimal

@dataclass(frozen=True)
class Expense:
    category: str
    amount: Decimal

def parse(text: str) -> tuple[Expense, ...]:
    rows = (line.split(",") for line in text.splitlines() if line.strip())
    return tuple(Expense(category.strip(), Decimal(amount)) for category, amount in rows)

def report(expenses: tuple[Expense, ...]) -> str:
    totals: dict[str, Decimal] = {}  # local, so changing it keeps report pure
    for expense in expenses:
        totals[expense.category] = totals.get(expense.category, Decimal(0)) + expense.amount
    return "\n".join(f"{category}: {total}" for category, total in sorted(totals.items()))

# tally/io.py
from pathlib import Path

def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")

# tally/__main__.py
import sys
from pathlib import Path
from tally import core, io

print(core.report(core.parse(io.read(Path(sys.argv[1])))))
```

The output is text that `core` returns, so a test compares strings and needs no file.
