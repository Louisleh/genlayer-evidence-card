"""Exercise the real EvidenceCard Python methods with synthetic inputs and preset replies.

Run as an isolated, single-process example. No GenLayer package, wallet, model,
or network is used. The small adapter is a test double, not a VM emulator.
"""

import json
from pathlib import Path
import runpy
import sys
from types import ModuleType, SimpleNamespace
from unittest.mock import patch


HERE = Path(__file__).resolve().parent
CONTRACT = HERE.parent / "contracts" / "evidence_card.py"
FIXTURE = HERE / "reading_room.json"


class Rejected(ValueError):
    """Local equivalent of the contract's user-facing error."""


class Owners(dict):
    def get_or_insert_default(self, owner):
        return self.setdefault(owner, {})


def identity(value):
    return value


class LocalReplay:
    """Provide only the interfaces used by this version of EvidenceCard."""

    def __init__(self, source_url, source_text):
        self.source_url = source_url
        self.source_text = source_text
        self.inputs = []
        self.reply = None
        self.message = SimpleNamespace(sender_address="reader")
        module = ModuleType("genlayer")
        module.Address = str
        module.TreeMap = Owners
        module.allow_storage = identity
        module.gl = SimpleNamespace(
            Contract=object,
            message=self.message,
            public=SimpleNamespace(write=identity, view=identity),
            vm=SimpleNamespace(UserError=Rejected),
            nondet=SimpleNamespace(web=SimpleNamespace(render=self._render)),
            eq_principle=SimpleNamespace(prompt_non_comparative=self._prompt),
        )
        # Import exactly the contract in this checkout. Restore normal imports
        # immediately afterwards, even if a new SDK dependency breaks the demo.
        with patch.dict(sys.modules, {"genlayer": module}):
            contract = runpy.run_path(str(CONTRACT))["EvidenceCard"]
        self.card = contract()
        self.card.assessments = Owners()

    def _render(self, url, *, mode):
        if mode != "text" or url != self.source_url:
            raise AssertionError("Only the synthetic source is available")
        return self.source_text

    def _prompt(self, get_input, *, task, criteria):
        if not task.strip() or not criteria.strip():
            raise AssertionError("Expected both prompt instructions")
        self.inputs.append(get_input())
        if self.reply is None:
            raise AssertionError("Supply a fixed model response")
        return self.reply


def replay():
    fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
    local = LocalReplay(fixture["source_url"], fixture["source_text"])
    for case in fixture["cards"]:
        local.reply = json.dumps(case["reply"], ensure_ascii=False)
        local.card.assess_claim(case["card_id"], case["claim"], fixture["source_url"])
    return local.card.get_my_assessments()


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2, ensure_ascii=False, sort_keys=True))
