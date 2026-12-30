"""Shared pure-stdlib TeX-to-inline and TeX-to-plain-text helpers.

Used by both ``devtools.render_asymptotics`` (compact inline-solidus table math, plain
popover prose normalization, and ARIA labels) and ``devtools.render_contributors`` (plain
asymptotic/general-theorem profile credits). Keeping this module strictly pure-stdlib
preserves the hosted build's change-scoped import closure (never importing
``cases.asymptotic`` or ``sqpack``).
"""

from __future__ import annotations

import re

_CMD_RE = re.compile(r"\\([A-Za-z]+)")
_NUMBER_RE = re.compile(r"[0-9]+(?:\.[0-9]+)?")
_FRAC_COMMANDS: frozenset[str] = frozenset({"frac", "tfrac", "dfrac"})
_MULTIPLICATIVE_COMMANDS: frozenset[str] = frozenset(
    {
        "sqrt",
        "lfloor",
        "lceil",
        "left",
        "bigl",
        "Bigl",
        "sin",
        "cos",
        "tan",
        "log",
        "ln",
        "exp",
        "min",
        "max",
        "sup",
        "inf",
        "operatorname",
        "mathrm",
        "mathit",
        "mathbf",
        "mathcal",
        "mathbb",
        "alpha",
        "beta",
        "gamma",
        "delta",
        "epsilon",
        "varepsilon",
        "theta",
        "kappa",
        "lambda",
        "mu",
        "nu",
        "pi",
        "rho",
        "sigma",
        "tau",
        "phi",
        "chi",
        "psi",
        "omega",
        "Delta",
        "Theta",
        "Omega",
        "Sigma",
        "Pi",
    }
)
_BLACKBOARD_LETTERS: dict[str, str] = {
    "N": "\u2115",
    "Q": "\u211a",
    "R": "\u211d",
    "Z": "\u2124",
}
_CALLIGRAPHIC_LETTERS: dict[str, str] = {
    "M": "\u2133",
}
_PLAIN_TOKENS: tuple[tuple[str, str], ...] = (
    (r"\Rightarrow", " implies "),
    (r"\implies", " implies "),
    (r"\iff", " iff "),
    (r"\to", " to "),
    (r"\thinspace", " "),
    (r"\varepsilon", "\u03b5"),
    (r"\epsilon", "\u03b5"),
    (r"\approx", "\u2248"),
    (r"\lesssim", "\u2272"),
    (r"\forall", "\u2200"),
    (r"\exists", "\u2203"),
    (r"\notin", "\u2209"),
    (r"\infty", "\u221e"),
    (r"\rfloor", "\u230b"),
    (r"\lfloor", "\u230a"),
    (r"\rceil", "\u2309"),
    (r"\lceil", "\u2308"),
    (r"\rVert", "\u2016"),
    (r"\lVert", "\u2016"),
    (r"\times", " \u00d7 "),
    (r"\cdot", " \u00b7 "),
    (r"\alpha", "\u03b1"),
    (r"\beta", "\u03b2"),
    (r"\gamma", "\u03b3"),
    (r"\delta", "\u03b4"),
    (r"\theta", "\u03b8"),
    (r"\kappa", "\u03ba"),
    (r"\lambda", "\u03bb"),
    (r"\rho", "\u03c1"),
    (r"\phi", "\u03c6"),
    (r"\psi", "\u03c8"),
    (r"\sigma", "\u03c3"),
    (r"\tau", "\u03c4"),
    (r"\chi", "\u03c7"),
    (r"\ell", "\u2113"),
    (r"\ldots", "\u2026"),
    (r"\setminus", " \u2216 "),
    (r"\cup", " \u222a "),
    (r"\cap", " \u2229 "),
    (r"\Delta", "\u0394"),
    (r"\Theta", "\u0398"),
    (r"\Omega", "\u03a9"),
    (r"\Sigma", "\u03a3"),
    (r"\Pi", "\u03a0"),
    (r"\pi", "\u03c0"),
    (r"\nu", "\u03bd"),
    (r"\mu", "\u03bc"),
    (r"\pm", "\u00b1"),
    (r"\ast", "*"),
    (r"\cong", "\u2245"),
    (r"\circ", "\u2218"),
    (r"\sim", "\u223c"),
    (r"\leq", "\u2264"),
    (r"\geq", "\u2265"),
    (r"\neq", "\u2260"),
    (r"\le", "\u2264"),
    (r"\ge", "\u2265"),
    (r"\ne", "\u2260"),
    (r"\gg", "\u226b"),
    (r"\ll", "\u226a"),
    (r"\in", "\u2208"),
    (r"\qquad", " "),
    (r"\quad", " "),
    (r"\left", ""),
    (r"\right", ""),
    (r"\Bigl", ""),
    (r"\Bigr", ""),
    (r"\bigl", ""),
    (r"\bigr", ""),
)
URL_SPLIT_RE = re.compile(r"(https?://\S+)")
_URL_SPLIT_RE = URL_SPLIT_RE
_ASCII_LE_RE = re.compile(r"(?<![<>=!])<=(?!=)")
_ASCII_GE_RE = re.compile(r"(?<![<>=!])>=(?!=)")
_ASCII_APPROX_RE = re.compile(r"(?<![~=])~=(?!=)")
_ASCII_SQRT_RE = re.compile(r"(?<![A-Za-z0-9_.])sqrt\(")


def read_braced(text: str, pos: int) -> tuple[str, int] | None:
    """Read a balanced ``{...}`` group starting at or after ``pos`` (skipping whitespace)."""
    n = len(text)
    while pos < n and text[pos].isspace():
        pos += 1
    if pos >= n or text[pos] != "{":
        return None
    depth = 0
    i = pos
    while i < n:
        ch = text[i]
        if ch == "\\" and i + 1 < n and text[i + 1] in "{}\\":
            i += 2
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[pos + 1 : i], i + 1
        i += 1
    return None


def _has_top_level_add_sub(expr: str) -> bool:
    """Return True iff ``expr`` contains a binary ``+`` or ``-`` at delimiter depth 0."""
    brace = 0
    paren = 0
    bracket = 0
    seen_atom = False
    prev_nonspace = ""
    i = 0
    n = len(expr)
    while i < n:
        ch = expr[i]
        if ch == "\\" and i + 1 < n:
            m = _CMD_RE.match(expr, i)
            if m:
                i = m.end()
                seen_atom = True
                prev_nonspace = m.group(0)
                continue
            i += 2
            seen_atom = True
            prev_nonspace = expr[i - 2 : i]
            continue
        if ch == "{":
            brace += 1
        elif ch == "}":
            brace = max(0, brace - 1)
        elif ch == "(":
            paren += 1
        elif ch == ")":
            paren = max(0, paren - 1)
        elif ch == "[":
            bracket += 1
        elif ch == "]":
            bracket = max(0, bracket - 1)
        elif (
            brace == 0
            and paren == 0
            and bracket == 0
            and ch in "+-"
            and seen_atom
            and prev_nonspace not in ("(", "[", "{", ",", "+", "-", "=")
        ):
            return True
        if not ch.isspace():
            seen_atom = True
            prev_nonspace = ch
        i += 1
    return False


def _match_delimited_pair(expr: str, open_tok: str, close_tok: str) -> int | None:
    """Return end index after a matching ``open_tok`` ... ``close_tok`` pair at index 0."""
    if not expr.startswith(open_tok):
        return None
    depth = 0
    i = 0
    n = len(expr)
    while i < n:
        if expr.startswith(open_tok, i):
            depth += 1
            i += len(open_tok)
            continue
        if expr.startswith(close_tok, i):
            depth -= 1
            i += len(close_tok)
            if depth == 0:
                return i
            continue
        if expr[i] == "\\" and i + 1 < n and expr[i + 1] in "{}\\":
            i += 2
            continue
        i += 1
    return None


def _is_tight_denominator_atom(expr: str) -> bool:
    """Return True iff ``expr`` binds tightly enough as an unparenthesized slash denominator."""
    s = expr.strip()
    if not s:
        return False
    end: int | None = None
    if s[0] == "(":
        end = _match_delimited_pair(s, "(", ")")
    elif s.startswith(r"\lfloor"):
        end = _match_delimited_pair(s, r"\lfloor", r"\rfloor")
    elif s.startswith(r"\lceil"):
        end = _match_delimited_pair(s, r"\lceil", r"\rceil")
    elif s.startswith(r"\sqrt"):
        pos = len(r"\sqrt")
        if pos < len(s) and s[pos] == "[":
            close_sq = s.find("]", pos + 1)
            if close_sq == -1:
                return False
            pos = close_sq + 1
        braced = read_braced(s, pos)
        end = braced[1] if braced is not None else None
    elif (num_m := _NUMBER_RE.match(s)) is not None:
        end = num_m.end()
    elif s[0].isalpha():
        end = 1
    elif (cmd_m := _CMD_RE.match(s)) is not None and cmd_m.group(1) not in _FRAC_COMMANDS:
        end = cmd_m.end()

    if end is None:
        return False

    n = len(s)
    while end < n and s[end] in "^_":
        pos = end + 1
        if pos >= n:
            return False
        if s[pos] == "{":
            braced = read_braced(s, pos)
            if braced is None:
                return False
            end = braced[1]
        else:
            end = pos + 1
    return end == n


def _followed_by_implicit_mult(tex: str, pos: int) -> bool:
    """Return True iff ``tex[pos:]`` begins with an exponent or implicit factor."""
    n = len(tex)
    i = pos
    while i < n:
        if tex[i].isspace():
            i += 1
            continue
        if tex[i] == "\\" and i + 1 < n and tex[i + 1] in ",:;! ":
            i += 2
            continue
        break
    if i >= n:
        return False
    ch = tex[i]
    if ch == "^":
        return True
    if ch in "+-=<>.,;:?!)]}&":
        return False
    if ch == "\\":
        m = _CMD_RE.match(tex, i)
        if m is None:
            return False
        return m.group(1) in _MULTIPLICATIVE_COMMANDS
    return ch.isalnum() or ch in "(["


def inline_table_math(tex: str) -> str:
    """Rewrite stacked ``\\frac``/``\\tfrac``/``\\dfrac`` commands into inline solidus form."""
    out: list[str] = []
    i = 0
    n = len(tex)
    while i < n:
        if tex[i] == "\\":
            m = _CMD_RE.match(tex, i)
            if m and m.group(1) in _FRAC_COMMANDS:
                first = read_braced(tex, m.end())
                if first is not None:
                    second = read_braced(tex, first[1])
                    if second is not None:
                        num = inline_table_math(first[0].strip())
                        den = inline_table_math(second[0].strip())
                        num_str = f"({num})" if _has_top_level_add_sub(num) else num
                        den_str = den if _is_tight_denominator_atom(den) else f"({den})"
                        frag = f"{num_str}/{den_str}"
                        if _followed_by_implicit_mult(tex, second[1]):
                            frag = f"({frag})"
                        out.append(frag)
                        i = second[1]
                        continue
        out.append(tex[i])
        i += 1
    return "".join(out)


def _replace_ascii_sqrt(text: str) -> str:
    """Convert balanced ASCII ``sqrt(...)`` calls into ``√x`` or ``√(...)``."""
    out: list[str] = []
    pos = 0
    n = len(text)
    while True:
        match = _ASCII_SQRT_RE.search(text, pos)
        if match is None:
            out.append(text[pos:])
            return "".join(out)
        out.append(text[pos : match.start()])
        # Find matching closing parenthesis starting at the '(' inside match.
        open_idx = match.end() - 1
        depth = 0
        close_idx = -1
        for idx in range(open_idx, n):
            ch = text[idx]
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0:
                    close_idx = idx
                    break
        if close_idx == -1:
            out.append(text[match.start() : match.end()])
            pos = match.end()
            continue
        inner = _replace_ascii_sqrt(text[open_idx + 1 : close_idx].strip())
        if re.fullmatch(r"[A-Za-z0-9]", inner):
            out.append(f"\u221a{inner}")
        else:
            out.append(f"\u221a({inner})")
        pos = close_idx + 1


def normalize_ascii_math_prose(text: str) -> str:
    """Replace raw ASCII ``<=``, ``>=``, and ``sqrt(...)`` in prose, sparing URLs.

    Never introduces typed Unicode arrows outside KaTeX.
    """
    parts = _URL_SPLIT_RE.split(text)
    out: list[str] = []
    for idx, part in enumerate(parts):
        if idx % 2 == 1:
            out.append(part)
            continue
        cleaned = _ASCII_LE_RE.sub("\u2264", part)
        cleaned = _ASCII_GE_RE.sub("\u2265", cleaned)
        cleaned = _ASCII_APPROX_RE.sub("\u2248", cleaned)
        cleaned = _replace_ascii_sqrt(cleaned)
        out.append(cleaned)
    return "".join(out)


def _wrap_frac_part(part: str, *, is_den: bool) -> str:
    if re.fullmatch(r"[A-Za-z0-9]+", part):
        if not is_den or len(part) == 1 or part.isdigit():
            return part
        return f"({part})"
    if re.fullmatch(r"\([^()]+\)(?:\^\([^()]+\)|\^[A-Za-z0-9]+)?", part):
        return part
    return f"({part})"


def _replace_braced_commands(text: str) -> str:
    """Expand nested ``\\text``, ``\\mathrm``, ``\\mathbb``, ``\\frac``, and ``\\sqrt``."""
    out: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        if text[i] == "\\":
            m = _CMD_RE.match(text, i)
            if m is not None:
                cmd = m.group(1)
                if cmd in ("text", "mathrm", "operatorname", "overline", "mathbf", "mathit"):
                    arg = read_braced(text, m.end())
                    if arg is not None:
                        out.append(_replace_braced_commands(arg[0]))
                        i = arg[1]
                        continue
                if cmd == "mathbb":
                    arg = read_braced(text, m.end())
                    if arg is not None:
                        key = arg[0].strip()
                        out.append(_BLACKBOARD_LETTERS.get(key, key))
                        i = arg[1]
                        continue
                if cmd == "mathcal":
                    arg = read_braced(text, m.end())
                    if arg is not None:
                        key = arg[0].strip()
                        out.append(_CALLIGRAPHIC_LETTERS.get(key, key))
                        i = arg[1]
                        continue
                if cmd in _FRAC_COMMANDS:
                    first = read_braced(text, m.end())
                    second = read_braced(text, first[1]) if first is not None else None
                    if first is not None and second is not None:
                        num = plain_formula(first[0])
                        den = plain_formula(second[0])
                        out.append(
                            f"{_wrap_frac_part(num, is_den=False)}/"
                            f"{_wrap_frac_part(den, is_den=True)}"
                        )
                        i = second[1]
                        continue
                if cmd == "sqrt":
                    pos = m.end()
                    root_idx: str | None = None
                    if pos < n and text[pos] == "[":
                        end_bracket = text.find("]", pos + 1)
                        if end_bracket != -1:
                            root_idx = plain_formula(text[pos + 1 : end_bracket])
                            pos = end_bracket + 1
                    arg = read_braced(text, pos)
                    if arg is not None:
                        inner = plain_formula(arg[0])
                        wrapped = inner if re.fullmatch(r"[A-Za-z0-9]", inner) else f"({inner})"
                        if root_idx is not None:
                            out.append(f"{wrapped}^(1/{root_idx})")
                        else:
                            out.append(f"\u221a{wrapped}")
                        i = arg[1]
                        continue
        if text[i] in ("^", "_") and i + 1 < n and text[i + 1] == "{":
            op = text[i]
            arg = read_braced(text, i + 1)
            if arg is not None:
                inner = plain_formula(arg[0])
                if op == "^" and inner == "*":
                    out.append("*")
                elif re.fullmatch(r"[A-Za-z0-9]+", inner) or (
                    len(inner) == 1 and inner.isalpha()
                ):
                    out.append(f"{op}{inner}")
                else:
                    out.append(f"{op}({inner})")
                i = arg[1]
                continue
        out.append(text[i])
        i += 1
    return "".join(out)


def plain_formula(tex: str) -> str:
    """Convert compact TeX bound formulas into readable plain Unicode text.

    Replaces arrows with words (``implies``, ``iff``, ``to``) so rendered text never emits
    typed Unicode arrows outside KaTeX.
    """
    # A spacing or alignment command ends at the word it precedes only while that word is
    # still a command of its own, so these go before `\\text{...}` is expanded.
    text = re.sub(r"\\(?:begin|end)\{[a-z]+\*?\}|(?<!\\)&", " ", tex)
    text = re.sub(r"(?:[,;](?:\s|\\q?quad(?![A-Za-z]))*|\s*)\\\\\s*", "; ", text)
    text = re.sub(r"\\q?quad(?![A-Za-z])", " ", text)
    text = _replace_braced_commands(text)
    text = re.sub(
        "(?<=[A-Za-z0-9)\u2016])\\\\(max|min|log|ln|sup|inf|deg|liminf|limsup|lim)(?![A-Za-z])",
        r" \1",
        text,
    )
    text = re.sub(r"\\(max|min|log|ln|sup|inf|deg|liminf|limsup|lim)(?![A-Za-z])", r"\1", text)
    for src, dst in _PLAIN_TOKENS:
        text = re.sub(rf"{re.escape(src)}(?![A-Za-z])", dst, text)
    for src, dst in ((r"\,", " "), (r"\;", " "), (r"\:", " "), (r"\ ", " "), (r"\!", "")):
        text = text.replace(src, dst)
    lbrace_sentinel = "\x00LBRACE\x00"
    rbrace_sentinel = "\x00RBRACE\x00"
    text = text.replace(r"\{", lbrace_sentinel).replace(r"\}", rbrace_sentinel)
    text = text.replace("^*", "*")
    text = text.replace("{", "").replace("}", "")
    text = text.replace(lbrace_sentinel, "{").replace(rbrace_sentinel, "}")
    text = normalize_ascii_math_prose(text)
    text = re.sub(r"(\d+/\d+)([A-Za-z])", r"(\1)\2", text)
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub("([\u2308\u230a(])\\s+", r"\1", text)
    text = re.sub("\\s+([\u2309\u230b)])", r"\1", text)
    return re.sub("\u2016\\s+([A-Za-z0-9]+)\\s*\u2016", "\u2016\\1\u2016", text)


def clean_prose_scripts(text: str) -> str:
    """Turn inline ASCII TeX ``^{...}`` / ``_{...}`` scripts and ASCII math into plain text."""

    def _sub(match: re.Match[str]) -> str:
        op, body = match.group(1), match.group(2)
        if op == "^" and body == "*":
            return "*"
        if re.fullmatch(r"[A-Za-z0-9]+", body):
            return f"{op}{body}"
        return f"{op}({body})"

    cleaned = re.sub(r"([_^])\{([^{}]+)\}", _sub, text)
    return normalize_ascii_math_prose(cleaned)
