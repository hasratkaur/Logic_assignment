import re
from formulas import Atom, Not, And, Or, Imp, ForAll, Exists


class Parser:
    def __init__(self, text: str):
        self.tokens = self.tokenize(text)
        self.pos = 0

    def tokenize(self, text: str):
        token_pattern = r"\s*(->|forall|exists|[()&|~.,]|[A-Za-z][A-Za-z0-9]*)"
        return re.findall(token_pattern, text)

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def consume(self, expected=None):
        current = self.peek()

        if current is None:
            raise ValueError("Unexpected end of formula")

        if expected is not None and current != expected:
            raise ValueError(f"Expected '{expected}', but got '{current}'")

        self.pos += 1
        return current

    def parse(self):
        formula = self.parse_implication()

        if self.peek() is not None:
            raise ValueError(f"Unexpected token at end: {self.peek()}")

        return formula

    def parse_implication(self):
        left = self.parse_or()

        if self.peek() == "->":
            self.consume("->")
            right = self.parse_implication()
            return Imp(left, right)

        return left

    def parse_or(self):
        left = self.parse_and()

        while self.peek() == "|":
            self.consume("|")
            right = self.parse_and()
            left = Or(left, right)

        return left

    def parse_and(self):
        left = self.parse_not()

        while self.peek() == "&":
            self.consume("&")
            right = self.parse_not()
            left = And(left, right)

        return left

    def parse_not(self):
        if self.peek() == "~":
            self.consume("~")
            return Not(self.parse_not())

        return self.parse_quantifier()

    def parse_quantifier(self):
        if self.peek() == "forall":
            self.consume("forall")
            variable = self.consume()
            self.consume(".")
            body = self.parse_implication()
            return ForAll(variable, body)

        if self.peek() == "exists":
            self.consume("exists")
            variable = self.consume()
            self.consume(".")
            body = self.parse_implication()
            return Exists(variable, body)

        return self.parse_atom()

    def parse_atom(self):
        # Handle bracketed formula: (P(a) -> Q(a))
        if self.peek() == "(":
            self.consume("(")
            formula = self.parse_implication()
            self.consume(")")
            return formula

        name = self.consume()

        # Handle predicate with terms: P(a), R(x,y)
        if self.peek() == "(":
            self.consume("(")
            terms = []

            if self.peek() != ")":
                while True:
                    terms.append(self.consume())

                    if self.peek() == ",":
                        self.consume(",")
                    else:
                        break

            self.consume(")")
            return Atom(name, tuple(terms))

        # Handle simple atom: P
        return Atom(name)


def parse_formula(text: str):
    parser = Parser(text)
    return parser.parse()