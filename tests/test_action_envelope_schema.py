import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker


SCHEMA_PATH = Path(__file__).parents[1] / "contracts" / "v1" / "action-envelope.schema.json"
SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
VALIDATOR = Draft202012Validator(SCHEMA, format_checker=FormatChecker())


def envelope(**overrides):
    value = {
        "version": 1,
        "request_id": "123e4567-e89b-42d3-a456-426614174000",
        "issued_at": "2026-12-21T18:00:00Z",
        "expires_at": "2026-12-21T18:01:00Z",
        "nonce": "abcdefghijklmnopqrstuvwx",
        "issuer": {"device_id": "device-1", "module": "micro-helper"},
        "audience": "jarvis",
        "capability": "assistant.read",
        "operation": "workspace.inspect",
        "resource": "workspace:demo",
        "arguments_sha256": "a" * 64,
        "signature": {
            "algorithm": "Ed25519",
            "key_id": "device-key-1",
            "value": "A" * 86,
        },
    }
    value.update(overrides)
    return value


def errors(value):
    return list(VALIDATOR.iter_errors(value))


def test_low_risk_request_does_not_require_approval_reference():
    assert errors(envelope(requested_risk="low")) == []


def test_elevated_request_requires_approval_reference():
    assert any(
        error.validator == "required" and "approval_reference" in error.message
        for error in errors(envelope(requested_risk="elevated"))
    )


def test_critical_request_requires_approval_reference():
    assert any(
        error.validator == "required" and "approval_reference" in error.message
        for error in errors(envelope(requested_risk="critical"))
    )


def test_elevated_request_accepts_structural_approval_reference():
    assert errors(envelope(
        requested_risk="elevated",
        approval_reference="approval-ref-123456",
    )) == []


def test_critical_request_accepts_structural_approval_reference():
    assert errors(envelope(
        requested_risk="critical",
        approval_reference="approval-ref-123456",
    )) == []
