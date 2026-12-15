# Velavan Parcel Service (JRBA Section 2 – Software Programmer)

- **Student**: Roshan Shashikant Pawar (`URK23AI1043`)
- **College**: Karunya Institute of Technology and Sciences (`777`)
- **Repository**: https://github.com/sroshanpawar/jrba-programmer-URK23AI1043

## Setup & Tests

```bash
pip install -r requirements.txt
python -m pytest -v
python bench.py
```

## CLI Commands

| Command | What it does | Exit codes |
| --- | --- | --- |
| `python vps.py summary <bookings.csv>` | Loads bookings, prints valid/rejected counts, total charge, and service breakdown. | `0` on success; `1` if file not found. |
| `python vps.py export <bookings.csv> <output.json>` | Exports `valid_count`, `rejected`, `total_charge`, and `parcels` to JSON (creating parent directories if needed). | `0` on success; `1` if file not found. |
| `python vps.py route <from> <to> [--roads <file>]` | Finds shortest road route using Dijkstra's algorithm (defaults to `data/roads.csv`). | `0` on route found or no route; `1` if file not found or unknown town. |
