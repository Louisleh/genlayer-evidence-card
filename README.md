# EvidenceCard for GenLayer

A testnet experiment about a narrow question. Does a particular source support a particular claim?

**[Try the offline example](#run-the-example)** · [Read the synthetic case](examples/reading_room.json) · [Inspect the contract](contracts/evidence_card.py)

## One notice, three claims

Imagine a reading room that opens at 09:00 on Saturdays and closes at 17:00. Its notice says nothing about ticket prices.

| Claim | Preset verdict | Why |
| --- | --- | --- |
| It opens at 09:00 on Saturdays. | `SUPPORTED` | The notice says exactly that. |
| Saturday admission is free. | `INSUFFICIENT` | The price is missing. |
| It closes at 20:00 on Saturdays. | `CONTRADICTED` | The notice gives 17:00. |

## Run the example

From the repository root, use CPython 3.12 or 3.13 with its standard library. No installation, account, wallet, API key or internet connection is needed for this path.

```sh
python3 -I -S -B examples/replay.py
python3 -I -S -B -m unittest discover -s tests/offline -v
```

The first command prints a JSON object keyed by card ID. For example, `admission` contains this assessment.

```json
{
  "claim": "Saturday admission is free.",
  "rationale": "The notice lists opening hours but gives no admission price.",
  "source_url": "https://reading-room.invalid/hours",
  "verdict": "INSUFFICIENT"
}
```

The [offline tests](tests/offline/test_replay.py) run ten checks. The [example script](examples/replay.py) imports the actual Python contract with a temporary stand-in for the SDK. It supplies the notice and **fixed model replies** from the fixture, runs the contract’s input assembly, JSON extraction, validation and views, and keeps the results in memory. A new process starts empty.

Try changing the admission claim in your local copy while leaving the reply untouched. The stored verdict will stay the same because you supplied it. The replay demonstrates how the contract handles a reply. It cannot demonstrate whether a model would choose that verdict.

## What the contract checks

`assess_claim(card_id, claim, source_url)` checks for a nonempty ID and claim, a literal `https://` prefix, and a new ID for the sender. Two senders can use the same ID. The explicit-owner view looks up another sender’s card, so keep private information out of claims.

The contract asks GenLayer to render the source and assess it using the Equivalence Principle. Its Python code accepts three verdict strings and requires a nonempty rationale after string conversion. The prompt asks for exactly two fields and one grounded sentence. Python does not fully enforce that schema or verify grounding. The prefix check alone does not validate the URL. A missing pair of braces raises a user error. Invalid JSON inside the extracted braces raises a decoder error.

## Existing GenLayer tests

[The five direct-mode tests](tests/direct/test_evidence_card.py) use GenLayer-specific pytest fixtures and mocked web and prompt responses. The commands below belong in an environment already configured for the SDK, testing suite and linter in [requirements.txt](requirements.txt). The linter follows a moving branch. The offline example above is independent of those tools.

```sh
python -m pytest tests/direct/test_evidence_card.py -v
genvm-lint check contracts/evidence_card.py
```

The offline checks do not exercise the VM, transaction rollback, live sources, model judgment, consensus or finality.

## Historical Studionet references

The original project reported the deployment and write below. They are historical testnet references. The offline replay does not connect to the explorer or revalidate network state.

- Contract: [`0x3862eB875bA112F8eB2C32dfFD54365f45593089`](https://explorer-studio.genlayer.com/address/0x3862eB875bA112F8eB2C32dfFD54365f45593089)
- Deployment transaction: [`0xf9e32cc6ceeb1ae13c5561fcacb2b6a1c6835dd49cb009561a69ae31fdc8620f`](https://explorer-studio.genlayer.com/tx/0xf9e32cc6ceeb1ae13c5561fcacb2b6a1c6835dd49cb009561a69ae31fdc8620f)
- Reported write transaction: [`0x7319a875868b1e5b7e79c63c79e2d85f97246888f02b3ce768a314a1baec81d7`](https://explorer-studio.genlayer.com/tx/0x7319a875868b1e5b7e79c63c79e2d85f97246888f02b3ce768a314a1baec81d7)
- Reported result: `FINALIZED`, `MAJORITY_AGREE`, execution `SUCCESS`

The original project reported a `SUPPORTED` assessment of GenLayer documentation.

## Intended extensions

- Multi-source evidence cards
- Explicit freshness timestamps and source-version hashes
- Contradiction challenges and appeals
- Structured confidence and falsifier fields
- Public dashboards for research and governance claims

## Security and limitations

- The contract judges supplied public text; it does not prove that a source is honest or complete.
- Source availability and page changes can affect later assessments.
- LLM consensus bounds model disagreement but does not eliminate model error.
- No token, trading, or payment functionality is included.

Built from the official GenLayer project boilerplate for Testnet Bradbury.
