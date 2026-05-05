from formulas import And, Or, Imp, Not, ForAll, Exists, Atom


class Sequent:
    def __init__(self, left, right):
        self.left = list(left)
        self.right = list(right)

    def __str__(self):
        left_str = ", ".join(str(f) for f in self.left)
        right_str = ", ".join(str(f) for f in self.right)
        return f"{left_str} ⊢ {right_str}"


class Prover:
    def __init__(self):
        self.max_depth = 40
        self.visited = set()
        self.fresh_counter = 0

    def fresh_term(self):
        self.fresh_counter += 1
        return f"c{self.fresh_counter}"

    def sequent_key(self, sequent):
        left = tuple(sorted(str(f) for f in sequent.left))
        right = tuple(sorted(str(f) for f in sequent.right))
        return left, right

    def collect_terms_from_formula(self, formula):
        if isinstance(formula, Atom):
            return set(formula.terms)

        if isinstance(formula, Not):
            return self.collect_terms_from_formula(formula.formula)

        if isinstance(formula, (And, Or, Imp)):
            return (
                self.collect_terms_from_formula(formula.left)
                | self.collect_terms_from_formula(formula.right)
            )

        if isinstance(formula, (ForAll, Exists)):
            return self.collect_terms_from_formula(formula.body)

        return set()

    def collect_terms(self, sequent):
        terms = set()
        for f in sequent.left + sequent.right:
            terms |= self.collect_terms_from_formula(f)

        if not terms:
            terms.add("a")

        return sorted(terms)

    def prove(self, sequent, depth=0):
        print(f"Depth {depth}: {sequent}")

        if depth > self.max_depth:
            return False

        key = self.sequent_key(sequent)
        if key in self.visited:
            return False
        self.visited.add(key)

        # Identity rule
        for f in sequent.left:
            if f in sequent.right:
                return True

        terms = self.collect_terms(sequent)

        # -------------------
        # LEFT rules
        # -------------------
        for f in list(sequent.left):

            if isinstance(f, And):
                new_left = [x for x in sequent.left if x != f]
                return self.prove(
                    Sequent(new_left + [f.left, f.right], sequent.right),
                    depth + 1
                )

            if isinstance(f, Or):
                new_left = [x for x in sequent.left if x != f]
                return (
                    self.prove(Sequent(new_left + [f.left], sequent.right), depth + 1)
                    and
                    self.prove(Sequent(new_left + [f.right], sequent.right), depth + 1)
                )

            if isinstance(f, Imp):
                new_left = [x for x in sequent.left if x != f]
                return (
                    self.prove(Sequent(new_left, sequent.right + [f.left]), depth + 1)
                    and
                    self.prove(Sequent(new_left + [f.right], sequent.right), depth + 1)
                )

            if isinstance(f, Not):
                new_left = [x for x in sequent.left if x != f]
                return self.prove(
                    Sequent(new_left, sequent.right + [f.formula]),
                    depth + 1
                )

            # forall left: instantiate using known terms
            if isinstance(f, ForAll):
                new_left = [x for x in sequent.left if x != f]

                for t in terms:
                    instance = f.body.substitute(f.variable, t)
                    if instance not in new_left:
                        return self.prove(
                            Sequent(new_left + [f, instance], sequent.right),
                            depth + 1
                        )

            # exists left: introduce fresh term
            if isinstance(f, Exists):
                new_left = [x for x in sequent.left if x != f]
                fresh = self.fresh_term()
                instance = f.body.substitute(f.variable, fresh)

                return self.prove(
                    Sequent(new_left + [instance], sequent.right),
                    depth + 1
                )

        # -------------------
        # RIGHT rules
        # -------------------
        for f in list(sequent.right):

            if isinstance(f, And):
                new_right = [x for x in sequent.right if x != f]
                return (
                    self.prove(Sequent(sequent.left, new_right + [f.left]), depth + 1)
                    and
                    self.prove(Sequent(sequent.left, new_right + [f.right]), depth + 1)
                )

            if isinstance(f, Or):
                new_right = [x for x in sequent.right if x != f]
                return self.prove(
                    Sequent(sequent.left, new_right + [f.left, f.right]),
                    depth + 1
                )

            if isinstance(f, Imp):
                new_right = [x for x in sequent.right if x != f]
                return self.prove(
                    Sequent(sequent.left + [f.left], new_right + [f.right]),
                    depth + 1
                )

            if isinstance(f, Not):
                new_right = [x for x in sequent.right if x != f]
                return self.prove(
                    Sequent(sequent.left + [f.formula], new_right),
                    depth + 1
                )

            # forall right: introduce fresh term
            if isinstance(f, ForAll):
                new_right = [x for x in sequent.right if x != f]
                fresh = self.fresh_term()
                instance = f.body.substitute(f.variable, fresh)

                return self.prove(
                    Sequent(sequent.left, new_right + [instance]),
                    depth + 1
                )

            # exists right: instantiate using known terms
            if isinstance(f, Exists):
                new_right = [x for x in sequent.right if x != f]

                for t in terms:
                    instance = f.body.substitute(f.variable, t)
                    if instance not in new_right:
                        return self.prove(
                            Sequent(sequent.left, new_right + [f, instance]),
                            depth + 1
                        )

        return False