"""Check English answer claims against a short policy. Uses only the standard library."""

import argparse
import json
import re
from pathlib import Path


POLICY = (
    "Returns are accepted within 30 days of delivery. "
    "Return shipping is free for damaged items."
)
EXAMPLES = {
    "supported": "Customers have thirty days after delivery to make a return.",
    "unsupported": "Returns are accepted within 60 days of delivery.",
    "mixed": "Returns are accepted within 30 days of delivery, and return shipping is free.",
}

# Treat wrapped lines as prose and keep decimals intact.
BOUNDARY = re.compile(r"(?<=[.!?])\s+|;\s*")
JOIN = re.compile(r",?\s+and\s+", re.I)
CLAUSE = re.compile(
    r"^(?:[\w'-]+\s+){1,6}(?:is|are|can|must|may|will|has|have|"
    r"accepts?|allows?|requires?|costs?|ships?|covers?)\b", re.I
)
# A qualifier may apply to both sides. Keep ambiguous conjunctions together.
QUALIFIER = re.compile(
    r"\b(if|unless|except|only|when|provided|subject to|as long as)\b", re.I
)


def statements(text):
    return [part.strip() for part in BOUNDARY.split(text) if part.strip()]


def claims(answer):
    for sentence in statements(answer):
        parts = JOIN.split(sentence)
        if (len(parts) > 1 and not QUALIFIER.search(sentence)
                and all(CLAUSE.match(part) for part in parts)):
            yield from parts
        else:
            yield sentence


def normalized(text):
    # Normalize presentation while keeping internal punctuation such as price
    # decimals, percent signs, and minus signs meaningful.
    text = " ".join(text.casefold().split()).removesuffix(".")
    text = re.sub(r"\bthirty days\b", "30 days", text)
    # Rewrite whole claims only, so qualifiers cannot disappear in the match.
    window = re.fullmatch(
        r"(?:customers|you) have (\d+) days after (delivery|purchase) to make a return", text
    )
    if window:
        days, start = window.groups()
        return f"returns are accepted within {days} days of {start}"
    return text


def check_claims(reference, answer):
    """Return ordered verdicts with exact policy evidence or None."""
    evidence = {}
    for sentence in statements(reference):
        evidence.setdefault(normalized(sentence), sentence)

    results = []
    for claim in claims(answer):
        source = evidence.get(normalized(claim))
        results.append({
            "claim": claim,
            "verdict": "supported" if source is not None else "unsupported",
            "evidence": source,
        })
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="*", metavar="FILE",
                        help="reference and answer files (UTF-8), or omit both for examples")
    args = parser.parse_args()
    if not args.files:
        result = {name: check_claims(POLICY, answer) for name, answer in EXAMPLES.items()}
    elif len(args.files) == 2:
        try:
            result = check_claims(*(Path(p).read_text(encoding="utf-8-sig") for p in args.files))
        except (OSError, UnicodeError) as error:
            parser.exit(1, f"Cannot read input: {error}\n")
    else:
        parser.error("supply both the reference file and the answer file")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
