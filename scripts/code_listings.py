# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Abhishek Sengar

import ast
import html
import io
import keyword
import tokenize

TOKEN_CLASSES = {tokenize.STRING: "code-string", tokenize.NUMBER: "code-number"}
FSTRING_TOKENS = {
    getattr(tokenize, name) for name in ("FSTRING_START", "FSTRING_MIDDLE", "FSTRING_END") if hasattr(tokenize, name)
}


def load_definitions(source_path):
    source = source_path.read_text()
    lines = source.splitlines()
    definitions = {}
    for node in ast.parse(source).body:
        first_line = min([node.lineno] + [item.lineno for item in getattr(node, "decorator_list", [])])
        for name in defined_names(node):
            definitions[name] = "\n".join(lines[first_line - 1:node.end_lineno])
    return definitions


def defined_names(node):
    if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
        return [node.name]
    if isinstance(node, ast.Assign):
        return [target.id for target in node.targets if isinstance(target, ast.Name)]
    return []


def render_listing(definitions, names):
    unknown = [name for name in names if name not in definitions]
    if unknown:
        raise SystemExit(f"listings name code that does not exist: {', '.join(unknown)}")
    return highlight("\n\n".join(definitions[name] for name in names))


def highlight(source):
    lines = source.splitlines(keepends=True)
    rendered, position = [], (1, 0)
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        if token.type in (tokenize.ENDMARKER, tokenize.INDENT, tokenize.DEDENT):
            continue
        rendered.append(html.escape(text_between(lines, position, token.start)))
        rendered.append(render_token(token, text_between(lines, token.start, token.end)))
        position = token.end
    return "".join(rendered).rstrip()


def text_between(lines, start, end):
    start_row, start_column = start
    end_row, end_column = end
    if start_row > len(lines):
        return ""
    if start_row == end_row:
        return lines[start_row - 1][start_column:end_column]
    middle = lines[start_row:end_row - 1]
    last = lines[end_row - 1][:end_column] if end_row <= len(lines) else ""
    return lines[start_row - 1][start_column:] + "".join(middle) + last


def render_token(token, text):
    escaped = html.escape(text)
    css_class = TOKEN_CLASSES.get(token.type)
    if token.type in FSTRING_TOKENS:
        css_class = "code-string"
    if token.type == tokenize.NAME and keyword.iskeyword(token.string):
        css_class = "code-keyword"
    return f'<span class="{css_class}">{escaped}</span>' if css_class else escaped
