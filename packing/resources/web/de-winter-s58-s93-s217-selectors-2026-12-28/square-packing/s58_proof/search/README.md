# Search

These two programs found the table and the boxes. The check does not need them. They use floating point.

1. [find_weights.cpp](find_weights.cpp) solves a linear program for the weights. It alternates with a search for positions where a tile claims too little, which become constraints, and a search for shifts that lower the total weight, which become rows (mode `full`).
2. [find_tree.cpp](find_tree.cpp) checks the table at every position. With `COLLECT=1` it lists the places where a tile claims less than the threshold. Mode `fix` of find_weights adds these places to the linear program. Steps 1 and 2 are repeated until the total weight is well below 58.
3. The rows with the least weight are left out in steps, from 4,906 rows to 843. After each step the weights are computed again.
4. The shifts stay as they are (mode `zero`). Linear program and check take turns until no place is left. Then the weights are rounded up to multiples of 2⁻²⁶.

The lines at the top of each program explain how to compile and start it.
