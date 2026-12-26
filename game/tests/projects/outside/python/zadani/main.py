import json
import sys
from pathlib import Path

path = Path("expenses.json")
amounts = json.loads(path.read_text()) if path.exists() else {}
for line in sys.stdin:
    command, *args = line.split()
    if command == "pridej":
        category, value = args
        amount = int(value)
        if amount <= 0:
            print("chyba")
            continue
        amounts[category] = amounts.get(category, 0) + amount
        path.write_text(json.dumps(amounts))
    elif command == "soucet":
        print(amounts.get(args[0], 0))
    elif command == "celkem":
        print(sum(amounts.values()))
