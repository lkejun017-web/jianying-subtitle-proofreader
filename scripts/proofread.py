#!/usr/bin/env python3
"""Review a manuscript, apply explicitly selected edits, or verify caption readback."""
import argparse
import difflib
import json
import re
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path

if __package__:
    from .manuscript import load_manuscript
else:
    from manuscript import load_manuscript

STAMP = r"(\d{2,}:[0-5]\d:[0-5]\d[,.]\d{3})"
TIMING = re.compile(r"^[ \t]*" + STAMP + r"[ \t]+-->[ \t]+" + STAMP + r"(?:[ \t]+[^\r\n]*)?$")
BREAK = re.compile(r"(\n(?:[ \t]*\n)+)")
MARKUP = re.compile(r"<[^>\n]+>|\{\\[^}\n]*\}")


def fail_if(condition, message):
    if condition:
        raise ValueError(message)


def check_text(s):
    fail_if(not isinstance(s, str) or not all(line.strip() for line in s.split("\n"))
            or "\r" in s or "\0" in s, "Expected nonempty caption text with no blank lines.")


def ms(s):
    h, m, sec, frac = map(int, re.split(r"[:,.]", s))
    return ((h * 60 + m) * 60 + sec) * 1000 + frac


@dataclass
class Captions:
    texts: list
    # SRT headers are kept verbatim. JSON represents visible text only.
    headers: list
    parts: list
    newline: str
    bom: bool

    @classmethod
    def read(cls, path):
        raw = Path(path).read_bytes()
        body = raw.decode("utf-8-sig")
        extension = Path(path).suffix.lower()
        if extension == ".json":
            rows = json.loads(body)
            fail_if(not isinstance(rows, list) or not rows, "Expected a nonempty JSON array of strings.")
            for row in rows:
                check_text(row)
            return cls(rows, [], [], "\n", False)
        fail_if(extension != ".srt", "Captions must be .srt or .json.")
        newlines = set(re.findall(r"\r\n|\r|\n", body))
        fail_if(len(newlines) != 1, "Expected consistent SRT line endings.")
        newline = newlines.pop()
        body = body.replace(newline, "\n")
        # Retain spaces on the final caption line as text, even without an EOF newline.
        end = body.find("\n", len(body.rstrip("\n \t")))
        if end < 0:
            end = len(body)
        parts = BREAK.split(body[:end])
        parts.append(body[end:])
        texts, headers = [], []
        prev = -1
        for i in range(0, len(parts), 2):
            fields = parts[i].split("\n", 2)
            err = f"Invalid or out-of-order SRT cue at row {i // 2 + 1}."
            fail_if(len(fields) != 3 or not fields[0].strip().isascii()
                    or not fields[0].strip().isdigit(), err)
            number, timing, text = fields
            match = TIMING.fullmatch(timing)
            fail_if(not match or ms(match[1]) >= ms(match[2]) or ms(match[1]) < prev, err)
            prev = ms(match[1])
            check_text(text)
            fail_if("-->" in text, "Possible missing blank line between SRT cues.")
            headers.append(number + "\n" + timing)
            texts.append(text)
        fail_if(not texts, "Empty SRT.")
        return cls(texts, headers, parts, newline, raw.startswith(b"\xef\xbb\xbf"))

    def encode(self, texts):
        if not self.headers:
            return (json.dumps(texts, ensure_ascii=False, indent=2) + "\n").encode()
        parts = self.parts.copy()
        for i, text in enumerate(texts):
            parts[i * 2] = self.headers[i] + "\n" + text
        return "".join(parts).replace("\n", self.newline).encode("utf-8-sig" if self.bom else "utf-8")


def normalize(text):
    # Suppress sentence punctuation. Keep signs, decimal points and apostrophes.
    value = unicodedata.normalize("NFC", text)
    value = re.sub(r"(?<!\d)[.,]|[.,](?!\d)", "", value)
    return re.sub(r"[\s，。！？；、!?;]", "", value)


def review(caps, manuscript):
    chunks = [normalize(s) for s in caps.texts]
    row_for_char = [i for i, s in enumerate(chunks, 1) for _ in s]
    left, right = "".join(chunks), normalize(manuscript)
    fail_if(not left or not right, "No comparable text.")
    fail_if(max(len(left), len(right)) > 16000, "Review long scripts in smaller matching sections.")
    changes = []
    if left == right:
        return {"rows": len(chunks), "differences": []}
    matcher = difflib.SequenceMatcher(None, left, right, autojunk=False)
    for op, a, b, c, d in matcher.get_opcodes():
        if op == "equal":
            continue
        if a == b:
            # An omission can fall exactly between cues. Keep both neighbors.
            rows = row_for_char[max(0, a - 1):a + 1]
        else:
            rows = row_for_char[a:b]
        changes.append({
            "rows": [rows[0], rows[-1]], "caption_span": left[a:b],
            "manuscript_span": right[c:d], "context": right[max(0, c-12):d+12],
        })
    return {"rows": len(chunks), "differences": changes}


def expected(caps, edits):
    fail_if(not isinstance(edits, list), "Edits must be a JSON array.")
    result = caps.texts.copy()
    seen = set()
    for e in edits:
        fail_if(not isinstance(e, dict) or set(e) != {"row", "before", "after"},
                "Every edit needs exactly row, before, after.")
        i = e["row"]
        fail_if(type(i) is not int or not 1 <= i <= len(result) or i in seen,
                f"Duplicate or invalid row {i!r}.")
        seen.add(i)
        old, new = e["before"], e["after"]
        fail_if(old != result[i - 1], f"Stale caption at row {i}. Re-read the source.")
        check_text(new)
        fail_if(old.count("\n") != new.count("\n") or "-->" in new,
                f"Unsafe line or cue change at row {i}.")
        fail_if(MARKUP.findall(old) != MARKUP.findall(new), f"Markup changed at row {i}.")
        result[i - 1] = new
    return result


def verify(caps, wanted, actual):
    fail_if(caps.headers != actual.headers, "Caption format, cue numbers or timing changed.")
    fail_if(len(actual.texts) != len(wanted), "Caption count changed.")
    mismatches = [i for i, pair in enumerate(zip(wanted, actual.texts), 1) if pair[0] != pair[1]]
    fail_if(mismatches, f"Unexpected text at rows {mismatches}.")
    return {"verified_rows": len(wanted), "timing": "matched" if caps.headers else "not_checked"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="cmd", required=True)
    for name in ("review", "apply", "verify"):
        p = commands.add_parser(name)
        p.add_argument("captions", type=Path, help="UTF-8 SRT or ordered JSON array of caption strings")
        if name == "review":
            p.add_argument("manuscript", type=Path)
        else:
            p.add_argument("edits", type=Path)
            p.add_argument("output" if name == "apply" else "readback", type=Path)
    args = parser.parse_args()
    try:
        caps = Captions.read(args.captions)
        if args.cmd == "review":
            result = review(caps, load_manuscript(args.manuscript))
        else:
            changes = json.loads(args.edits.read_text(encoding="utf-8-sig"))
            wanted = expected(caps, changes)
            if args.cmd == "verify":
                result = verify(caps, wanted, Captions.read(args.readback))
            else:
                fail_if(args.output.suffix.lower() != args.captions.suffix.lower(),
                        "Keep the input format for the new file.")
                data = caps.encode(wanted)
                with args.output.open("xb") as out:
                    out.write(data)
                result = {"file": str(args.output), "edits": len(changes)}
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, ValueError) as ex:
        parser.error(str(ex))


if __name__ == "__main__":
    main()
