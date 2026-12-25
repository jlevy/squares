#!/bin/bash
# replay.sh SIDE(1e-6: 7000000 or 6950000) WORKERS NAME : the whole check for one side in a NEW folder runs/NAME (pinned copies, fresh binary, exact cover, every class with its receipt, census): receipt.py
exec python3 -u -B "$(dirname "$0")/receipt.py" "${3:?name of a new folder}" "$1" "$2"
