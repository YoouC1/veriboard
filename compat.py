#!/usr/bin/env python3
"""compat.py - VeriBoard dual-track translation layer (inspired by bndrwe/bob).

VeriBoard's core is written once, in the Rattle Rust-dialect (``src/**/*.rt``):
ordinary Rust plus AnTT proof contracts (``requires { .. }``, ``ensures { .. }``,
``invariant { .. }``) and Rattle-only attributes (``#![dialect(Rust)]``,
``#[total]``).

Track A (this script): translate every ``.rt`` file into plain Rust under
``build/rs/`` so the local ``rustc`` can build the zero-dependency binary in
milliseconds.  Contracts are stripped from the executable code (they never run)
and recorded in ``build/contracts.json``.

Track B (Linux Rattle, anthropics/rattle): the same ``.rt`` files are the input
to the Rattle compiler, which turns each contract into an AnTT proof obligation
for the ``*_proved`` targets in ``kernel/``.  ``tools/check_contracts.py``
checks the structural obligations that do not need the Rattle toolchain.

Usage:  python3 compat.py [--check] [--quiet]
"""
from __future__ import annotations

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")
OUT = os.path.join(ROOT, "build", "rs")
MANIFEST = os.path.join(ROOT, "build", "contracts.json")

CONTRACT_KINDS = ("requires", "ensures", "invariant")


class Tok:
    __slots__ = ("kind", "text", "start", "end")

    def __init__(self, kind: str, text: str, start: int, end: int):
        self.kind = kind
        self.text = text
        self.start = start
        self.end = end


def tokenize(src: str) -> list[Tok]:
    """A small Rust tokenizer: enough to find identifiers, braces and to skip
    strings, chars, raw strings and comments without being fooled by them."""
    toks: list[Tok] = []
    i = 0
    n = len(src)
    while i < n:
        c = src[i]
        if c in " \t\r\n":
            i += 1
            continue
        if c == "/" and i + 1 < n and src[i + 1] == "/":
            j = src.find("\n", i)
            i = n if j < 0 else j
            continue
        if c == "/" and i + 1 < n and src[i + 1] == "*":
            depth = 1
            j = i + 2
            while j < n and depth > 0:
                if src.startswith("/*", j):
                    depth += 1
                    j += 2
                elif src.startswith("*/", j):
                    depth -= 1
                    j += 2
                else:
                    j += 1
            i = j
            continue
        # raw strings: r"..", r#".."#, br#".."#
        if c in "rb" and i + 1 < n:
            k = i
            if c == "b" and src[k + 1] == "r":
                k += 1
            if src[k] == "r":
                j = k + 1
                hashes = 0
                while j < n and src[j] == "#":
                    hashes += 1
                    j += 1
                if j < n and src[j] == '"':
                    end_pat = '"' + "#" * hashes
                    e = src.find(end_pat, j + 1)
                    e = n if e < 0 else e + len(end_pat)
                    toks.append(Tok("str", src[i:e], i, e))
                    i = e
                    continue
        if c == '"':
            j = i + 1
            while j < n:
                if src[j] == "\\":
                    j += 2
                    continue
                if src[j] == '"':
                    j += 1
                    break
                j += 1
            toks.append(Tok("str", src[i:j], i, j))
            i = j
            continue
        if c == "'":
            # char literal ('a', '\n', '\u{..}') vs lifetime ('a)
            if i + 1 < n and src[i + 1] == "\\":
                j = i + 2
                while j < n and src[j] != "'":
                    j += 1
                j = min(n, j + 1)
                toks.append(Tok("char", src[i:j], i, j))
                i = j
                continue
            if i + 2 < n and src[i + 2] == "'" and src[i + 1] != "'":
                toks.append(Tok("char", src[i : i + 3], i, i + 3))
                i += 3
                continue
            toks.append(Tok("punct", "'", i, i + 1))
            i += 1
            continue
        if c.isalpha() or c == "_":
            j = i + 1
            while j < n and (src[j].isalnum() or src[j] == "_"):
                j += 1
            toks.append(Tok("ident", src[i:j], i, j))
            i = j
            continue
        if c.isdigit():
            j = i + 1
            while j < n and (src[j].isalnum() or src[j] in "_."):
                # do not swallow a range operator `..`
                if src[j] == "." and j + 1 < n and src[j + 1] == ".":
                    break
                j += 1
            toks.append(Tok("num", src[i:j], i, j))
            i = j
            continue
        toks.append(Tok("punct", c, i, i + 1))
        i += 1
    return toks


def blank_preserving_newlines(text: str) -> str:
    return "".join("\n" if ch == "\n" else " " for ch in text)


def translate(src: str, rel: str) -> tuple[str, list[dict], dict]:
    """Return (rust_source, contracts, stats)."""
    toks = tokenize(src)
    edits: list[tuple[int, int, str]] = []
    contracts: list[dict] = []
    stats = {"total_attrs": 0, "dialect_attrs": 0, "contracts": 0, "proof_blocks": 0}

    # 1. Rattle-only attributes: #![dialect(..)] and #[total]
    for idx, t in enumerate(toks):
        if t.kind == "punct" and t.text == "#":
            # find the attribute group start
            j = idx + 1
            if j < len(toks) and toks[j].text == "!":
                j += 1
            if j < len(toks) and toks[j].text == "[":
                depth = 0
                k = j
                while k < len(toks):
                    if toks[k].text == "[":
                        depth += 1
                    elif toks[k].text == "]":
                        depth -= 1
                        if depth == 0:
                            break
                    k += 1
                if k < len(toks):
                    inner = src[toks[j].end : toks[k].start].strip()
                    if inner.startswith("dialect("):
                        edits.append((t.start, toks[k].end, blank_preserving_newlines(src[t.start : toks[k].end])))
                        stats["dialect_attrs"] += 1
                    elif inner == "total":
                        edits.append((t.start, toks[k].end, blank_preserving_newlines(src[t.start : toks[k].end])))
                        stats["total_attrs"] += 1

    # 2. Contract clauses and proof blocks
    current_fn = None
    current_fn_line = 0
    for idx, t in enumerate(toks):
        if t.kind == "ident" and t.text == "fn" and idx + 1 < len(toks) and toks[idx + 1].kind == "ident":
            current_fn = toks[idx + 1].text
            current_fn_line = src.count("\n", 0, t.start) + 1
        if t.kind != "ident":
            continue
        if t.text in CONTRACT_KINDS or t.text == "proof":
            # must be followed by `{` (allow a `where`-free simple form only)
            j = idx + 1
            if j >= len(toks) or toks[j].text != "{":
                continue
            # skip if it is a field/method access like `x.requires`
            if idx > 0 and toks[idx - 1].text == ".":
                continue
            depth = 0
            k = j
            while k < len(toks):
                if toks[k].text == "{":
                    depth += 1
                elif toks[k].text == "}":
                    depth -= 1
                    if depth == 0:
                        break
                k += 1
            if k >= len(toks):
                continue
            start = t.start
            end = toks[k].end
            body = src[toks[j].end : toks[k].start].strip()
            body_one_line = re.sub(r"\s+", " ", body)
            if t.text == "proof":
                repl = "/* proof: " + body_one_line.replace("*/", "* /") + " */"
                stats["proof_blocks"] += 1
            else:
                repl = "/* " + t.text + ": " + body_one_line.replace("*/", "* /") + " */"
                contracts.append(
                    {
                        "file": rel,
                        "function": current_fn,
                        "fn_line": current_fn_line,
                        "kind": t.text,
                        "expr": body_one_line,
                        "line": src.count("\n", 0, start) + 1,
                    }
                )
                stats["contracts"] += 1
            nl = src[start:end].count("\n")
            repl = repl + "\n" * nl
            edits.append((start, end, repl))

    # apply edits from the end
    edits.sort(key=lambda e: e[0], reverse=True)
    out = src
    last_start = len(src) + 1
    for start, end, repl in edits:
        if end > last_start:
            continue  # overlapping edit (nested attribute), skip
        out = out[:start] + repl + out[end:]
        last_start = start
    return out, contracts, stats


def main() -> int:
    args = sys.argv[1:]
    quiet = "--quiet" in args
    check_only = "--check" in args
    files: list[str] = []
    for dirpath, _dirnames, filenames in os.walk(SRC):
        for fn in sorted(filenames):
            if fn.endswith(".rt"):
                files.append(os.path.join(dirpath, fn))
    files.sort()
    if not files:
        print("compat.py: no .rt sources under src/", file=sys.stderr)
        return 1

    all_contracts: list[dict] = []
    proved: list[dict] = []
    total_stats = {"files": 0, "contracts": 0, "total_attrs": 0, "dialect_attrs": 0, "proof_blocks": 0}
    os.makedirs(OUT, exist_ok=True)
    for path in files:
        rel = os.path.relpath(path, SRC)
        with open(path, "r", encoding="utf-8") as f:
            src = f.read()
        rust, contracts, stats = translate(src, rel)
        all_contracts.extend(contracts)
        for c in contracts:
            pass
        # proved targets: functions whose name ends in _proved
        for m in re.finditer(r"\bfn\s+([A-Za-z_][A-Za-z0-9_]*_proved)\b", src):
            proved.append({"file": rel, "function": m.group(1), "line": src.count("\n", 0, m.start()) + 1})
        out_path = os.path.join(OUT, rel[:-3] + ".rs")
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        if not check_only:
            with open(out_path, "w", encoding="utf-8") as f:
                f.write(rust)
        total_stats["files"] += 1
        for k in ("contracts", "total_attrs", "dialect_attrs", "proof_blocks"):
            total_stats[k] += stats[k]

    manifest = {
        "schema": "veriboard.contracts/v1",
        "track": "A=rustc (contracts stripped) / B=Rattle+AnTT (contracts proved)",
        "stats": total_stats,
        "proved_targets": proved,
        "contracts": all_contracts,
    }
    if not check_only:
        os.makedirs(os.path.dirname(MANIFEST), exist_ok=True)
        with open(MANIFEST, "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=1, sort_keys=True)
    if not quiet:
        print(
            "compat.py: %d .rt files -> build/rs | %d contracts | %d proved targets | %d #[total] | %d proof blocks"
            % (
                total_stats["files"],
                total_stats["contracts"],
                len(proved),
                total_stats["total_attrs"],
                total_stats["proof_blocks"],
            )
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
