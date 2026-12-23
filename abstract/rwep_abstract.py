# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Abhishek Sengar

from __future__ import annotations

import sys
from dataclasses import dataclass
from fractions import Fraction
from typing import Mapping

GOALS = {"afford": "afford", "buy": "afford", "cheaper": "compare", "arrive": "arrive"}
CHANGES = {"add": "raise budget", "save": "raise budget"}
LIMITS = {"before"}
DAYS = {"monday": 1, "tuesday": 2, "wednesday": 3, "thursday": 4, "friday": 5, "saturday": 6, "sunday": 7}
OPERATIONS = {
    "add": sum,
    "subtract": lambda amounts: amounts[0] - amounts[1],
    "smallest": min,
    "largest": max,
}


@dataclass(frozen=True)
class World:
    items: frozenset[str]
    facts: Mapping[str, Fraction]


@dataclass(frozen=True)
class Meaning:
    word: str
    role: str
    value: str = ""


@dataclass(frozen=True)
class Step:
    name: str
    operation: str
    inputs: tuple[str, ...] = ()


@dataclass(frozen=True)
class Unknown:
    reason: str


Result = Fraction | Unknown
Results = Mapping[str, Result]


SMALL_SHOP = World(
    items=frozenset({"pizza", "pasta", "kettle", "toaster"}),
    facts={
        "budget": Fraction(20),
        "price of pizza": Fraction(12),
        "price of pasta": Fraction(9),
        "delivery day for kettle": Fraction(DAYS["wednesday"]),
    },
)


def answer(message: str, world: World) -> str:
    meanings = read(message, world)
    steps = wire(meanings)
    results = execute(steps, world)
    return print_reply(steps, results)


def read(message: str, world: World) -> tuple[Meaning, ...]:
    words = message.lower().replace(",", " ").replace("?", " ").split()
    return tuple(meaning_of(word, world) for word in words)


def meaning_of(word: str, world: World) -> Meaning:
    if word in GOALS:
        return Meaning(word, "goal", GOALS[word])
    if word in CHANGES:
        return Meaning(word, "change", CHANGES[word])
    if word in world.items:
        return Meaning(word, "item", word)
    if word in LIMITS:
        return Meaning(word, "limit", word)
    if word in DAYS:
        return Meaning(word, "day", word)
    if word.isdecimal():
        return Meaning(word, "amount", word)
    return Meaning(word, "filler")


def wire(meanings: tuple[Meaning, ...]) -> tuple[Step, ...]:
    goals = values_with_role(meanings, "goal")
    items = values_with_role(meanings, "item")
    changes = values_with_role(meanings, "change")
    amounts = values_with_role(meanings, "amount")
    limits = values_with_role(meanings, "limit")
    days = values_with_role(meanings, "day")
    has_one_deadline = len(items) == len(limits) == len(days) == 1
    if goals == ("arrive",) and has_one_deadline and not changes + amounts:
        return wire_arrival(items[0], days)
    if limits or days:
        return ()
    prices = tuple(Step(f"price of {item}", "look up") for item in items)
    if goals == ("afford",) and items and len(changes) == len(amounts) <= 1:
        return prices + wire_affordability(prices, amounts)
    if goals == ("compare",) and len(items) == 2 and not changes + amounts:
        return prices + wire_comparison(prices)
    return ()


def wire_affordability(prices: tuple[Step, ...], amounts: tuple[str, ...]) -> tuple[Step, ...]:
    total = Step("total", "add", names_of(prices))
    budget = Step("budget", "look up")
    if not amounts:
        return total, budget, Step("money left", "subtract", ("budget", "total"))
    extra = Step("extra", "amount", amounts)
    raised = Step("raised budget", "add", ("budget", "extra"))
    return total, budget, extra, raised, Step("money left", "subtract", ("raised budget", "total"))


def wire_comparison(prices: tuple[Step, ...]) -> tuple[Step, ...]:
    return (
        Step("lowest", "smallest", names_of(prices)),
        Step("highest", "largest", names_of(prices)),
        Step("difference", "subtract", ("highest", "lowest")),
    )


def wire_arrival(item: str, days: tuple[str, ...]) -> tuple[Step, ...]:
    delivery = Step(f"delivery day for {item}", "look up")
    deadline = Step("deadline", "day", days)
    return delivery, deadline, Step("days to spare", "subtract", ("deadline", delivery.name))


def execute(steps: tuple[Step, ...], world: World) -> dict[str, Result]:
    results: dict[str, Result] = {}
    for step in steps:
        results[step.name] = run_step(step, results, world)
    return results


def run_step(step: Step, results: Results, world: World) -> Result:
    if step.operation == "look up":
        return world.facts.get(step.name, Unknown(f"no {step.name} is recorded"))
    if step.operation == "amount":
        return Fraction(step.inputs[0])
    if step.operation == "day":
        return Fraction(DAYS[step.inputs[0]])
    inputs = [results[name] for name in step.inputs]
    for value in inputs:
        if isinstance(value, Unknown):
            return value
    return OPERATIONS[step.operation](inputs)


def print_reply(steps: tuple[Step, ...], results: Results) -> str:
    if not steps:
        return "I can't read that question yet."
    outcome = results[steps[-1].name]
    if isinstance(outcome, Unknown):
        return f"I don't know: {outcome.reason}."
    if steps[-1].name == "difference":
        return print_comparison(outcome, results)
    if steps[-1].name == "days to spare":
        return print_arrival(outcome)
    return print_affordability(outcome, results)


def print_affordability(money_left: Fraction, results: Results) -> str:
    condition = f"With {results['extra']} more: " if "extra" in results else ""
    if money_left < 0:
        return f"{condition}No, you are {-money_left} short."
    return f"{condition}Yes, with {money_left} left."


def print_arrival(days_to_spare: Fraction) -> str:
    if days_to_spare <= 0:
        return "No, it won't arrive in time."
    unit = "day" if days_to_spare == 1 else "days"
    return f"Yes, with {days_to_spare} {unit} to spare."


def print_comparison(difference: Fraction, results: Results) -> str:
    if difference == 0:
        return "They cost the same."
    cheapest = next(name for name, value in results.items() if value == results["lowest"])
    return f"The {cheapest.removeprefix('price of ')} is cheaper, by {difference}."


def values_with_role(meanings: tuple[Meaning, ...], role: str) -> tuple[str, ...]:
    return tuple(meaning.value for meaning in meanings if meaning.role == role)


def names_of(steps: tuple[Step, ...]) -> tuple[str, ...]:
    return tuple(step.name for step in steps)


if __name__ == "__main__":
    print(answer(" ".join(sys.argv[1:]), SMALL_SHOP))
