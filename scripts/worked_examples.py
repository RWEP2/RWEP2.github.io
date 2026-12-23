# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Abhishek Sengar

import html
import sys
from pathlib import Path

ABSTRACT_DIRECTORY = Path(__file__).resolve().parent.parent / "abstract"
sys.path.insert(0, str(ABSTRACT_DIRECTORY))

import rwep_abstract as model

OPERATION_WORDS = {
    "look up": "look up",
    "amount": "from the question",
    "day": "from the question",
    "add": "add",
    "subtract": "subtract",
    "smallest": "smallest of",
    "largest": "largest of",
}


def trace(question):
    meanings = model.read(question, model.SMALL_SHOP)
    steps = model.wire(meanings)
    results = model.execute(steps, model.SMALL_SHOP)
    return {
        "question": question,
        "meanings": meanings,
        "steps": steps,
        "results": results,
        "reply": model.print_reply(steps, results),
    }


def render_demo(questions):
    traces = [trace(question) for question in questions]
    tabs = "".join(
        f'<button type="button" class="question" role="tab" id="question-{index}" aria-controls="trace-{index}" '
        f'aria-selected="{"true" if index == 0 else "false"}">{html.escape(item["question"])}</button>'
        for index, item in enumerate(traces)
    )
    panels = "".join(render_panel(index, item) for index, item in enumerate(traces))
    return (f'<div class="demo" data-demo><div class="questions" role="tablist" aria-label="Example questions">{tabs}</div>'
            f'<div class="traces">{panels}</div></div>')


def render_panel(index, item):
    stages = (
        ("read", "Read", render_meanings(item)),
        ("wire", "Wire", render_steps(item)),
        ("execute", "Execute", render_results(item)),
        ("print", "Print", render_reply(item)),
    )
    body = "".join(
        f'<div class="trace-stage tone-{key}"><p class="trace-label">{label}</p>{content}</div>'
        for key, label, content in stages
    )
    return (f'<div class="trace" role="tabpanel" id="trace-{index}" aria-labelledby="question-{index}" tabindex="0">'
            f'<p class="trace-question">{html.escape(item["question"])}</p>{body}</div>')


def render_stage(question, stage):
    renderers = {"read": render_meanings, "wire": render_steps, "execute": render_results, "print": render_reply}
    return renderers[stage](trace(question))


def render_meanings(item):
    chips = "".join(
        f'<li class="{"is-filler" if meaning.role == "filler" else ""}"><b>{html.escape(meaning.word)}</b>'
        f'<span>{html.escape(meaning.role)}</span></li>'
        for meaning in item["meanings"]
    )
    return f'<ul class="word-chips">{chips}</ul>'


def render_steps(item):
    rows = "".join(
        f'<li><b>{html.escape(step.name)}</b><span>{html.escape(describe_step(step))}</span></li>'
        for step in item["steps"]
    )
    return f'<ol class="step-list">{rows}</ol>'


def describe_step(step):
    joined_inputs = ", ".join(step.inputs)
    return f"{OPERATION_WORDS[step.operation]} {joined_inputs}".strip()


def render_results(item):
    rows = "".join(
        f"<div><dt>{html.escape(name)}</dt><dd>{html.escape(describe_result(value))}</dd></div>"
        for name, value in item["results"].items()
    )
    return f'<dl class="result-list">{rows}</dl>'


def describe_result(value):
    return "unknown" if isinstance(value, model.Unknown) else str(value)


def render_reply(item):
    return f'<p class="reply">{html.escape(item["reply"])}</p>'


def render_reply_table(questions):
    rows = "".join(
        f'<tr><td>{html.escape(item["question"])}</td><td>{len(item["steps"])}</td><td>{html.escape(item["reply"])}</td></tr>'
        for item in map(trace, questions)
    )
    return ('<table><thead><tr><th scope="col">Question</th><th scope="col">Steps</th>'
            f'<th scope="col">Reply</th></tr></thead><tbody>{rows}</tbody></table>')
