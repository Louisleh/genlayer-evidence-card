"""Direct-mode tests for the EvidenceCard Intelligent Contract."""

import json


def _address(raw):
    from genlayer import Address

    return Address(raw)


def _mock_assessment(vm, verdict="SUPPORTED", rationale="The source states the claim."):
    vm.mock_web(
        r".*example\.com/evidence.*",
        {"status": 200, "body": "Primary-source evidence text."},
    )
    response = "```json\n" + json.dumps(
        {"verdict": verdict, "rationale": rationale}
    ) + "\n```"

    def template_hook(_vm, request):
        if "ExecPromptTemplate" in request:
            return {"ok": response}
        return None

    vm._gl_call_hook = template_hook


def test_assess_and_store_supported_claim(direct_vm, direct_deploy, direct_alice):
    contract = direct_deploy("contracts/evidence_card.py")
    direct_vm.sender = direct_alice
    _mock_assessment(direct_vm)

    contract.assess_claim(
        "card-001",
        "The program has an active points system.",
        "https://example.com/evidence",
    )

    result = contract.get_assessment(_address(direct_alice), "card-001")
    assert result["verdict"] == "SUPPORTED"
    assert result["rationale"] == "The source states the claim."
    assert result["source_url"] == "https://example.com/evidence"


def test_rejects_duplicate_card_id(direct_vm, direct_deploy, direct_alice):
    contract = direct_deploy("contracts/evidence_card.py")
    direct_vm.sender = direct_alice
    _mock_assessment(direct_vm)

    contract.assess_claim("same", "Claim", "https://example.com/evidence")
    with direct_vm.expect_revert("Evidence card already exists"):
        contract.assess_claim("same", "Another claim", "https://example.com/evidence")


def test_rejects_non_https_source(direct_vm, direct_deploy, direct_alice):
    contract = direct_deploy("contracts/evidence_card.py")
    direct_vm.sender = direct_alice

    with direct_vm.expect_revert("Invalid evidence card"):
        contract.assess_claim("bad", "Claim", "http://example.com/evidence")


def test_rejects_invalid_consensus_verdict(direct_vm, direct_deploy, direct_alice):
    contract = direct_deploy("contracts/evidence_card.py")
    direct_vm.sender = direct_alice
    _mock_assessment(direct_vm, verdict="MAYBE")

    with direct_vm.expect_revert("Invalid verdict"):
        contract.assess_claim("bad-verdict", "Claim", "https://example.com/evidence")


def test_users_have_independent_card_namespaces(
    direct_vm, direct_deploy, direct_alice, direct_bob
):
    contract = direct_deploy("contracts/evidence_card.py")
    _mock_assessment(direct_vm)

    direct_vm.sender = direct_alice
    contract.assess_claim("shared", "Alice claim", "https://example.com/evidence")

    direct_vm.sender = direct_bob
    contract.assess_claim("shared", "Bob claim", "https://example.com/evidence")

    assert contract.get_assessment(_address(direct_alice), "shared")["claim"] == "Alice claim"
    assert contract.get_assessment(_address(direct_bob), "shared")["claim"] == "Bob claim"
