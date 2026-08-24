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

The contract rejects non-HTTPS evidence, duplicate card IDs, unknown verdicts, and empty rationales.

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
