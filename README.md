# Grounded or Not

A small, offline checker for English support answers. Give it a policy and an answer. For each claim it recognizes, it returns a verdict and quotes the policy sentence that supports it.

## Run it

Use Python 3.9 or later. From the repository directory, run the three built-in examples with one command.

```sh
python checker.py
```

To check your own text, save the policy and answer in two UTF-8 files and pass them in that order.

```sh
python checker.py policy.txt answer.txt
```

For example, the demo policy says “Return shipping is free for damaged items.” The claim “Return shipping is free” gets an `unsupported` verdict because it drops the condition. A mixed answer gets a separate result for each recognized claim.

The file command prints a JSON array in answer order. Each entry has a `claim`, a `verdict`, and `evidence` containing the original policy text or `null`. Python callers can use `from checker import check_claims` and call `check_claims(reference, answer)` directly.

## How it decides

The checker splits text at sentence endings and semicolons. In an answer, it also splits an “and” joining two clauses when both have a recognizable subject and verb. It keeps sentences with words such as “unless” or “only” together to avoid detaching a condition.

A claim earns `supported` when the whole claim matches a policy statement after folding case, collapsing whitespace, dropping a final period, and treating “thirty days” as “30 days.” Internal punctuation, negation, and other quantities participate in the match. `unsupported` means the checker could not establish support. This includes both missing evidence and contradictions.

For return windows, “Customers have 30 days after delivery to make a return” also matches “Returns are accepted within 30 days of delivery.” The rule keeps the number of days and the starting event. A calendar month can vary in length, so “within a month” still receives `unsupported` against the 30-day policy.

## Check the results

```sh
python -m unittest
```

The tests check verdicts, quoted evidence, and claim order for the three examples. Ten labeled return-window pairs cover equivalent wording and changes to the deadline, starting event, unit, polarity, or item condition. A separate test exercises the file CLI and checks that it distinguishes $1.50 from $150.

## Where it falls short

The return-window rule covers a few common phrasings. “The return period lasts 30 days from delivery” still gets `unsupported`. Clause splitting is also heuristic, and the checker cannot reconcile later exceptions across sentences. With more time, I would evaluate the rules on independently written claims from a second policy.
