import itertools
import re
import sys

HW6 = [
    ("Exercise 1(a)", "{{¬A, ¬W, V}, {A, I}, {W, M}, {¬V}, {¬E, ¬I}, {¬E, ¬M}, {E}}"),
    ("Exercise 1(b)", "{{¬A, ¬W, V}, {A, I}, {W, M}, {¬V}, {¬E, ¬I}, {¬E, ¬M}, {¬E}}"),
    ("Exercise 2(a)", "{{A, ¬B, C}, {B, C}, {¬A, C}, {B, ¬C}, {¬B}}"),
    ("Exercise 2(b)", "{{A, ¬B}, {A, C}, {¬B, C}, {¬A, B}, {B, ¬C}, {¬A, ¬C}}"),
    ("Exercise 3", "{{P, Q, ¬R}, {¬P, R}, {P, ¬Q, S}, {¬P, ¬Q, ¬R}, {P, ¬S}}"),
    ("Exercise 4", "{{¬P1, P2, P3}, {P1, P3, P4}, {¬P3, ¬P6}, {P1, P3, ¬P4}, {¬P2, ¬P5}, {¬P2, P5}, {¬P3, P6}}"),
]

FLAGS = ["--dp", "--dpll", "--steps", "--hw6"]

USAGE = [
    'usage: python dp_dpll.py "{{A, ¬B}, {B}}" [--dp | --dpll] [--steps]',
    "       python dp_dpll.py --hw6 [--dp | --dpll] [--steps]",
]


def complement(lit):
    if lit.startswith("¬"):
        return lit[1:]
    return "¬" + lit


def atom(lit):
    return lit.lstrip("¬")


def show_clause(clause):
    if not clause:
        return "∅"
    return "{" + ", ".join(clause) + "}"


def show_set(numbered):
    if not numbered:
        return "empty"
    parts = []
    for label, clause in numbered:
        parts.append(f"({label}) {show_clause(clause)}")
    return ", ".join(parts)


def parse_clause_set(text):
    text = text.strip()
    if not text.startswith("{") or not text.endswith("}"):
        raise ValueError("a clause set starts with { and ends with }")
    inner = text[1:-1].strip()
    if inner == "":
        return []
    if re.sub(r"\{[^{}]*\}", "", inner).strip(", ") != "":
        raise ValueError("could not read the clause set")
    clauses = []
    for part in re.findall(r"\{([^{}]*)\}", inner):
        clause = []
        for piece in part.split(","):
            lit = piece.strip().replace("~", "¬")
            if lit == "":
                continue
            if not re.fullmatch(r"¬?[A-Za-z][A-Za-z0-9]*", lit):
                raise ValueError(f"not a literal: {piece.strip()}")
            if lit not in clause:
                clause.append(lit)
        clauses.append(clause)
    return clauses


def atoms_of(clauses):
    atoms = []
    for clause in clauses:
        for lit in clause:
            if atom(lit) not in atoms:
                atoms.append(atom(lit))
    return atoms


def make_interpretation(clauses, chosen):
    values = {}
    for a in atoms_of(clauses):
        values[a] = a in chosen
    return values


def occurs(numbered, lit):
    for label, clause in numbered:
        if lit in clause:
            return True
    return False


def find_unit(numbered):
    for label, clause in numbered:
        if len(clause) == 1:
            return label, clause[0]
    return None


def find_pure(numbered):
    for label, clause in numbered:
        for lit in clause:
            if not occurs(numbered, complement(lit)):
                return lit
    return None


def apply_unit(numbered, label, lit, steps):
    deleted = []
    changed = []
    new_numbered = []
    empty = False
    for other_label, clause in numbered:
        if lit in clause:
            deleted.append(f"({other_label})")
        elif complement(lit) in clause:
            new_clause = [x for x in clause if x != complement(lit)]
            new_label = other_label + "'"
            changed.append([other_label, new_label, new_clause])
            new_numbered.append([new_label, new_clause])
            if not new_clause:
                empty = True
        else:
            new_numbered.append([other_label, clause])
    line = f"Rule I with ({label}) {show_clause([lit])}: delete {', '.join(deleted)}"
    if changed:
        old_labels = []
        results = []
        for old_label, new_label, new_clause in changed:
            old_labels.append(f"({old_label})")
            results.append(f"({new_label}) {show_clause(new_clause)}")
        line += f"; delete {complement(lit)} from {', '.join(old_labels)}: {', '.join(results)}"
    if empty:
        steps.append(line + ". STOP.")
    else:
        steps.append(line + ".")
        steps.append("Clause set: " + show_set(new_numbered) + ".")
    return new_numbered, empty


def apply_pure(numbered, lit, steps):
    deleted = []
    new_numbered = []
    for label, clause in numbered:
        if lit in clause:
            deleted.append(f"({label})")
        else:
            new_numbered.append([label, clause])
    steps.append(f"Rule II, {lit} is pure ({complement(lit)} does not occur): delete {', '.join(deleted)}.")
    steps.append("Clause set: " + show_set(new_numbered) + ".")
    return new_numbered


def is_tautology(clause):
    for lit in clause:
        if complement(lit) in clause:
            return True
    return False


def already_in(numbered, clause):
    for label, other in numbered:
        if set(other) == set(clause):
            return True
    return False


def find_resolvent(numbered):
    best = None
    for i in range(len(numbered)):
        for j in range(i + 1, len(numbered)):
            first_label, first = numbered[i]
            second_label, second = numbered[j]
            for lit in first:
                if complement(lit) in second:
                    resolvent = [x for x in first if x != lit]
                    for x in second:
                        if x != complement(lit) and x not in resolvent:
                            resolvent.append(x)
                    if is_tautology(resolvent) or already_in(numbered, resolvent):
                        continue
                    if best is None or len(resolvent) < len(best[2]):
                        best = [first_label, second_label, resolvent]
    return best


def is_true(clause, chosen):
    for lit in clause:
        if lit in chosen:
            return True
    return False


def truth_table(numbered):
    clauses = [clause for label, clause in numbered]
    atoms = atoms_of(clauses)
    for values in itertools.product([True, False], repeat=len(atoms)):
        chosen = []
        for a, value in zip(atoms, values):
            if value:
                chosen.append(a)
            else:
                chosen.append("¬" + a)
        if all(is_true(clause, chosen) for clause in clauses):
            return chosen


def start(name, clauses):
    numbered = []
    steps = [name + ":"]
    for i, clause in enumerate(clauses):
        numbered.append([str(i + 1), clause])
        steps.append(f"({i + 1}) {show_clause(clause)}")
    return numbered, steps


def dp(clauses):
    numbered, steps = start("DP", clauses)
    if [] in clauses:
        steps.append("The clause set contains ∅. Answer: unsatisfiable.")
        return False, {}, steps
    next_number = len(numbered) + 1
    chosen = []
    while numbered:
        unit = find_unit(numbered)
        if unit:
            label, lit = unit
            chosen.append(lit)
            numbered, empty = apply_unit(numbered, label, lit, steps)
            if empty:
                steps.append("Answer: unsatisfiable.")
                return False, {}, steps
            continue
        lit = find_pure(numbered)
        if lit:
            chosen.append(lit)
            numbered = apply_pure(numbered, lit, steps)
            continue
        found = find_resolvent(numbered)
        if found is None:
            steps.append("Rules I and II cannot be applied and Rule III gives no new clause. Answer: satisfiable.")
            chosen += truth_table(numbered)
            return True, make_interpretation(clauses, chosen), steps
        first_label, second_label, resolvent = found
        numbered.append([str(next_number), resolvent])
        steps.append(f"Rule III (resolution): ({next_number}) {show_clause(resolvent)} from ({first_label}) and ({second_label}).")
        next_number += 1
    steps.append("The clause set is empty. Answer: satisfiable.")
    return True, make_interpretation(clauses, chosen), steps


def solve(numbered, next_number, chosen, steps):
    while True:
        if not numbered:
            steps.append("The clause set is empty.")
            return True, chosen
        unit = find_unit(numbered)
        if unit:
            label, lit = unit
            chosen = chosen + [lit]
            numbered, empty = apply_unit(numbered, label, lit, steps)
            if empty:
                return False, chosen
            continue
        lit = find_pure(numbered)
        if lit:
            chosen = chosen + [lit]
            numbered = apply_pure(numbered, lit, steps)
            continue
        break
    lit = numbered[0][1][0]
    steps.append(f"Rules I and II cannot be applied. Rule III (split rule) on {lit}.")
    steps.append(f"Split on {lit}, first problem: add ({next_number}) {show_clause([lit])}.")
    satisfiable, result = solve(numbered + [[str(next_number), [lit]]], next_number + 1, chosen, steps)
    if satisfiable:
        steps.append(f"Split on {lit}, first problem: satisfiable. The second problem is not needed.")
        return True, result
    steps.append(f"Split on {lit}, first problem: unsatisfiable.")
    steps.append(f"Split on {lit}, second problem: add ({next_number}) {show_clause([complement(lit)])}.")
    satisfiable, result = solve(numbered + [[str(next_number), [complement(lit)]]], next_number + 1, chosen, steps)
    if satisfiable:
        steps.append(f"Split on {lit}, second problem: satisfiable.")
    else:
        steps.append(f"Split on {lit}, second problem: unsatisfiable.")
    return satisfiable, result


def dpll(clauses):
    numbered, steps = start("DPLL", clauses)
    if [] in clauses:
        steps.append("The clause set contains ∅. Answer: unsatisfiable.")
        return False, {}, steps
    satisfiable, chosen = solve(numbered, len(numbered) + 1, [], steps)
    if not satisfiable:
        steps.append("Answer: unsatisfiable.")
        return False, {}, steps
    steps.append("Answer: satisfiable.")
    return True, make_interpretation(clauses, chosen), steps


def show_interpretation(values):
    if not values:
        return "Interpretation: any (there are no atoms)."
    parts = []
    for a in values:
        if values[a]:
            parts.append(a + " = T")
        else:
            parts.append(a + " = F")
    return "Interpretation: " + ", ".join(parts) + "."


def run(clauses, methods, show_steps):
    for name, method in methods:
        satisfiable, values, steps = method(clauses)
        if show_steps:
            for line in steps:
                print(line)
        elif satisfiable:
            print(name + ": satisfiable")
        else:
            print(name + ": unsatisfiable")
        if satisfiable:
            print(show_interpretation(values))
        print()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    flags = []
    texts = []
    for arg in sys.argv[1:]:
        if arg.startswith("--"):
            flags.append(arg)
        else:
            texts.append(arg)
    expected = 0 if "--hw6" in flags else 1
    unknown = [flag for flag in flags if flag not in FLAGS]
    if unknown or len(texts) != expected or ("--dp" in flags and "--dpll" in flags):
        for line in USAGE:
            print(line)
        sys.exit(1)
    methods = [("DP", dp), ("DPLL", dpll)]
    if "--dp" in flags:
        methods = [("DP", dp)]
    if "--dpll" in flags:
        methods = [("DPLL", dpll)]
    if "--hw6" in flags:
        for label, text in HW6:
            print(label + ": " + text)
            print()
            run(parse_clause_set(text), methods, "--steps" in flags)
        return
    try:
        clauses = parse_clause_set(texts[0])
    except ValueError as error:
        print("error: " + str(error))
        sys.exit(1)
    run(clauses, methods, "--steps" in flags)


if __name__ == "__main__":
    main()
