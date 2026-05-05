from dataclasses import dataclass
from typing import Tuple


class Formula:
    """Base class for all first-order logic formula objects."""

    def substitute(self, variable: str, term: str):
        """Replace a variable with a term inside the formula."""
        return self


@dataclass(frozen=True)
class Atom(Formula):
    name: str
    terms: Tuple[str, ...] = ()

    def substitute(self, variable: str, term: str):
        new_terms = tuple(term if t == variable else t for t in self.terms)
        return Atom(self.name, new_terms)

    def __str__(self):
        if self.terms:
            return f"{self.name}({', '.join(self.terms)})"
        return self.name


@dataclass(frozen=True)
class Not(Formula):
    formula: Formula

    def substitute(self, variable: str, term: str):
        return Not(self.formula.substitute(variable, term))

    def __str__(self):
        return f"~{self.formula}"


@dataclass(frozen=True)
class And(Formula):
    left: Formula
    right: Formula

    def substitute(self, variable: str, term: str):
        return And(
            self.left.substitute(variable, term),
            self.right.substitute(variable, term)
        )

    def __str__(self):
        return f"({self.left} & {self.right})"


@dataclass(frozen=True)
class Or(Formula):
    left: Formula
    right: Formula

    def substitute(self, variable: str, term: str):
        return Or(
            self.left.substitute(variable, term),
            self.right.substitute(variable, term)
        )

    def __str__(self):
        return f"({self.left} | {self.right})"


@dataclass(frozen=True)
class Imp(Formula):
    left: Formula
    right: Formula

    def substitute(self, variable: str, term: str):
        return Imp(
            self.left.substitute(variable, term),
            self.right.substitute(variable, term)
        )

    def __str__(self):
        return f"({self.left} -> {self.right})"


@dataclass(frozen=True)
class ForAll(Formula):
    variable: str
    body: Formula

    def substitute(self, variable: str, term: str):
        if self.variable == variable:
            return self
        return ForAll(self.variable, self.body.substitute(variable, term))

    def __str__(self):
        return f"forall {self.variable}. {self.body}"


@dataclass(frozen=True)
class Exists(Formula):
    variable: str
    body: Formula

    def substitute(self, variable: str, term: str):
        if self.variable == variable:
            return self
        return Exists(self.variable, self.body.substitute(variable, term))

    def __str__(self):
        return f"exists {self.variable}. {self.body}"