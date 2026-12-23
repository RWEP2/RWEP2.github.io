# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Abhishek Sengar

import random

ARTWORK_SEED = 7
WEIGHT_ROWS = 40
WEIGHTS_PER_ROW = 13
ROW_HEIGHT = 21
CANVAS_WIDTH = 760
CANVAS_HEIGHT = 820

NODES = {
    "afford": (330, 120, 104, "read"),
    "pizza": (478, 120, 96, "read"),
    "pasta": (626, 120, 108, "read"),
    "budget": (330, 300, 104, "wire"),
    "price of pizza": (478, 300, 150, "wire"),
    "price of pasta": (648, 300, 158, "wire"),
    "20": (330, 470, 64, "execute"),
    "12 + 9 = 21": (563, 470, 142, "execute"),
    "20 − 21 = −1": (446, 590, 152, "execute"),
    "No, you are 1 short.": (446, 720, 268, "print"),
}
WIRES = (
    ("afford", "budget"),
    ("pizza", "price of pizza"),
    ("pasta", "price of pasta"),
    ("budget", "20"),
    ("price of pizza", "12 + 9 = 21"),
    ("price of pasta", "12 + 9 = 21"),
    ("20", "20 − 21 = −1"),
    ("12 + 9 = 21", "20 − 21 = −1"),
    ("20 − 21 = −1", "No, you are 1 short."),
)
NODE_HEIGHT = 44
STAGE_ORDER = ("read", "wire", "execute", "print")


def render_hero_artwork():
    return (
        f'<svg class="hero-art" viewBox="0 0 {CANVAS_WIDTH} {CANVAS_HEIGHT}" role="img" aria-labelledby="hero-art-title">'
        '<title id="hero-art-title">A field of model weights fades into a small graph of readable steps that ends in '
        'the reply: No, you are 1 short.</title>'
        '<defs><linearGradient id="weight-fade" x1="0" x2="1"><stop offset="0" stop-color="#fff"/>'
        '<stop offset=".72" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<mask id="weight-mask"><rect width="{CANVAS_WIDTH}" height="{CANVAS_HEIGHT}" fill="url(#weight-fade)"/></mask></defs>'
        f'<g class="weights" mask="url(#weight-mask)">{render_weights()}</g>'
        f'<g class="wires">{"".join(render_wire(*wire) for wire in WIRES)}</g>'
        f'{"".join(render_node(label, *shape) for label, shape in NODES.items())}</svg>'
    )


def render_weights():
    generator = random.Random(ARTWORK_SEED)
    rows = []
    for row in range(WEIGHT_ROWS):
        weights = " ".join(f"{generator.uniform(-1, 1):+.3f}" for _ in range(WEIGHTS_PER_ROW))
        rows.append(f'<text x="0" y="{(row + 1) * ROW_HEIGHT - 6}">{weights}</text>')
    return "".join(rows)


def render_wire(start_label, end_label):
    start_x, start_y, _width, _tone = NODES[start_label]
    end_x, end_y, _width, tone = NODES[end_label]
    top, bottom = start_y + NODE_HEIGHT / 2, end_y - NODE_HEIGHT / 2
    middle = (top + bottom) / 2
    return (f'<path class="stroke-{tone} appear-{STAGE_ORDER.index(tone)}" '
            f'd="M{start_x} {top:g}C{start_x} {middle:g} {end_x} {middle:g} {end_x} {bottom:g}"/>')


def render_node(label, center_x, center_y, width, tone):
    left, top = center_x - width / 2, center_y - NODE_HEIGHT / 2
    return (f'<g class="node node-{tone} appear-{STAGE_ORDER.index(tone)}">'
            f'<rect x="{left:g}" y="{top:g}" width="{width}" height="{NODE_HEIGHT}" rx="12"/>'
            f'<text x="{center_x}" y="{center_y + 6}">{label}</text></g>')
