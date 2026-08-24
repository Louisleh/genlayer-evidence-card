# EvidenceCard for GenLayer

A GenLayer Intelligent Contract that uses decentralized AI consensus to assess whether a public source supports a claim.

## Why this belongs on GenLayer

A conventional deterministic contract cannot fetch public evidence and judge whether it supports a natural-language claim. EvidenceCard uses GenLayer's native web access, LLM execution, and Equivalence Principle to produce one of three bounded verdicts:

- `SUPPORTED`
- `INSUFFICIENT`
- `CONTRADICTED`

Each wallet has its own immutable card-ID namespace. Every stored assessment includes the claim, HTTPS source, verdict, and concise source-grounded rationale.

## Contract

`contracts/evidence_card.py`

Primary method:

```python
assess_claim(card_id: str, claim: str, source_url: str)
```

The contract rejects non-HTTPS evidence, duplicate card IDs, unknown verdicts, empty rationales, and malformed AI output.

## Live Studionet deployment

- Contract: [`0x3862eB875bA112F8eB2C32dfFD54365f45593089`](https://explorer-studio.genlayer.com/address/0x3862eB875bA112F8eB2C32dfFD54365f45593089)
- Deployment transaction: [`0xf9e32cc6ceeb1ae13c5561fcacb2b6a1c6835dd49cb009561a69ae31fdc8620f`](https://explorer-studio.genlayer.com/tx/0xf9e32cc6ceeb1ae13c5561fcacb2b6a1c6835dd49cb009561a69ae31fdc8620f)
- Verified write transaction: [`0x7319a875868b1e5b7e79c63c79e2d85f97246888f02b3ce768a314a1baec81d7`](https://explorer-studio.genlayer.com/tx/0x7319a875868b1e5b7e79c63c79e2d85f97246888f02b3ce768a314a1baec81d7)
- Result: `FINALIZED`, `MAJORITY_AGREE`, execution `SUCCESS`

The verified card assessed GenLayer's own network documentation and stored a `SUPPORTED` verdict under the deploying wallet.

## Verification

```bash
python -m pytest tests/direct/test_evidence_card.py -v
genvm-lint check contracts/evidence_card.py
```

The direct-mode suite covers successful consensus assessment, duplicate prevention, source validation, invalid model output, and per-wallet namespaces.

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
