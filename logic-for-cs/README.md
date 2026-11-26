# Logic for Computer Science

Homework programs for Logic for Computer Science, West University of Timișoara, 2026–2027.

## Requirements

Python 3. The programs use only the standard library, so there is nothing to install.

## Homework 6: DP and DPLL

```
git clone https://github.com/ataoytun/uni
cd uni/logic-for-cs
python hw6/dp_dpll.py --hw6 --steps
```

On Windows `py` can be used instead of `python`. This prints the DP and DPLL solutions of exercises 1–4.

### Input

A clause set is written as in the lecture notes, between quotes:

```
python hw6/dp_dpll.py "{{A, ¬B, C}, {B, C}, {¬B}}"
```

- `~` can be used instead of `¬`.
- `{}` inside the set is the empty clause. `{}` alone is the empty set of clauses.
- An atom is a letter followed by letters or digits, for example `P` or `P1`.

### Options

- `--dp`: run only DP
- `--dpll`: run only DPLL (without `--dp` or `--dpll` both are run)
- `--steps`: print every step, not only the answer
- `--hw6`: run the clause sets of exercises 1–4 instead of a given set

### How the program chooses

- Rule I uses the first clause with one literal.
- Rule II uses the first pure literal.
- DP, Rule III (resolution) adds the shortest resolvent that is not a tautology and is not already in the set. If there are more of the same length, the first one is taken (clauses are compared in order).
- DPLL, Rule III (split rule) splits on the first literal L of the first clause. The first problem adds {L}, the second problem adds the complement of L.
- Clauses changed by Rule I get a `'` after their number, for example (1) becomes (1').
- Satisfying interpretation: the literals used by Rules I and II (and by the split rule) are true, and atoms that were not used are F. When DP stops because Rule III gives no new clause, the values of the atoms that are left are found with a truth table, trying T first.

### Example

```
python hw6/dp_dpll.py "{{A, ¬B}, {B}}" --dp --steps
```

```
DP:
(1) {A, ¬B}
(2) {B}
Rule I with (2) {B}: delete (2); delete ¬B from (1): (1') {A}.
Clause set: (1') {A}.
Rule I with (1') {A}: delete (1').
Clause set: empty.
The clause set is empty. Answer: satisfiable.
Interpretation: A = T, B = T.
```

Without `--steps` only the answers are printed:

```
DP: satisfiable
Interpretation: A = T, B = T.

DPLL: satisfiable
Interpretation: A = T, B = T.
```
