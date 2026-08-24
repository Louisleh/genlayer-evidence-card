# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }

import json
from dataclasses import dataclass
from genlayer import *


@allow_storage
@dataclass
class EvidenceAssessment:
    card_id: str
    claim: str
    source_url: str
    verdict: str
    rationale: str


class EvidenceCard(gl.Contract):
    """AI-consensus assessment of a claim against a public source."""

    assessments: TreeMap[Address, TreeMap[str, EvidenceAssessment]]

    def __init__(self):
        pass

    def _assess(self, claim: str, source_url: str) -> dict:
        def get_input() -> str:
            source_text = gl.nondet.web.render(source_url, mode="text")
            return f"CLAIM:\n{claim}\n\nSOURCE:\n{source_text}"

        result = gl.eq_principle.prompt_non_comparative(
            get_input,
            task="""
Assess whether the SOURCE supports the CLAIM. Return only JSON with exactly:
{
  "verdict": "SUPPORTED" | "INSUFFICIENT" | "CONTRADICTED",
  "rationale": "one concise sentence grounded only in the source"
}
""",
            criteria="""
The output must be valid JSON with exactly verdict and rationale.
The verdict must be SUPPORTED, INSUFFICIENT, or CONTRADICTED.
The rationale must be one concise sentence based only on the supplied source.
Do not accept claims or details absent from the source.
""",
        )
        # LLMs occasionally wrap otherwise valid JSON in Markdown fences even
        # when told not to. Extract exactly the outer JSON object before the
        # deterministic validation below.
        start = result.find("{")
        end = result.rfind("}") + 1
        if start < 0 or end <= start:
            raise gl.vm.UserError("Invalid assessment JSON")
        return json.loads(result[start:end])

    @gl.public.write
    def assess_claim(self, card_id: str, claim: str, source_url: str) -> None:
        if not card_id or not claim or not source_url.startswith("https://"):
            raise gl.vm.UserError("Invalid evidence card")

        sender = gl.message.sender_address
        sender_cards = self.assessments.get_or_insert_default(sender)
        if card_id in sender_cards:
            raise gl.vm.UserError("Evidence card already exists")

        result = self._assess(claim, source_url)
        verdict = str(result.get("verdict", ""))
        rationale = str(result.get("rationale", ""))
        if verdict not in ("SUPPORTED", "INSUFFICIENT", "CONTRADICTED"):
            raise gl.vm.UserError("Invalid verdict")
        if not rationale:
            raise gl.vm.UserError("Missing rationale")

        sender_cards[card_id] = EvidenceAssessment(
            card_id=card_id,
            claim=claim,
            source_url=source_url,
            verdict=verdict,
            rationale=rationale,
        )

    @gl.public.view
    def get_assessment(self, owner: Address, card_id: str) -> dict:
        assessment = self.assessments[owner][card_id]
        return {
            "card_id": assessment.card_id,
            "claim": assessment.claim,
            "source_url": assessment.source_url,
            "verdict": assessment.verdict,
            "rationale": assessment.rationale,
        }

    @gl.public.view
    def get_my_assessments(self) -> dict:
        sender = gl.message.sender_address
        if sender not in self.assessments:
            return {}
        return {
            card_id: {
                "claim": card.claim,
                "source_url": card.source_url,
                "verdict": card.verdict,
                "rationale": card.rationale,
            }
            for card_id, card in self.assessments[sender].items()
        }
