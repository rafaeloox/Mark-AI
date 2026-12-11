"""Structured intent and delivery gates for a trusted laboratory caller.

No semantic classifier, authentication or permission grant is provided here.
"""
from dataclasses import dataclass
from enum import Enum


class Gate(Enum):
    READY = "ready"
    CLARIFY = "clarify"
    APPROVAL_REQUIRED = "approval_required"
    BLOCKED = "blocked"
    VERIFY = "verify"
    DELIVER = "deliver"
    INCOMPLETE = "incomplete"


class Risk(Enum):
    LOW = "low"
    ELEVATED = "elevated"
    PROHIBITED = "prohibited"


@dataclass(frozen=True)
class Intent:
    # Supplied by a trusted evaluator, never accepted as a model-issued grant.
    understood: bool
    missing: tuple[str, ...] = ()
    conflicts: tuple[str, ...] = ()
    decision_needed: bool = False
    decision_delegated: bool = False
    risk: Risk = Risk.LOW
    irreversible: bool = False


def _issues(items):
    return (type(items) is tuple and len(items) <= 16 and
            all(type(s) is str and 0 < len(s.strip()) <= 512 and len(s) <= 512 for s in items))


def assess(intent: Intent) -> Gate:
    """Return a necessary preflight state, not authorization to execute."""
    if not isinstance(intent, Intent):
        return Gate.BLOCKED
    if (any(type(v) is not bool for v in (intent.understood, intent.decision_needed,
            intent.decision_delegated, intent.irreversible)) or
            not isinstance(intent.risk, Risk) or not _issues(intent.missing) or
            not _issues(intent.conflicts)):
        return Gate.BLOCKED
    if intent.risk is Risk.PROHIBITED:
        return Gate.BLOCKED
    if not intent.understood or intent.missing or intent.conflicts:
        return Gate.CLARIFY
    if intent.decision_needed and not intent.decision_delegated:
        return Gate.CLARIFY
    if intent.risk is Risk.ELEVATED or intent.irreversible:
        # No approval bypass in this initial contract. A future independent
        # authorization layer must validate an approval bound to the action.
        return Gate.APPROVAL_REQUIRED
    return Gate.READY


class Evidence(Enum):
    PASS = "pass"
    FAIL = "fail"
    UNKNOWN = "unknown"


def assess_delivery(required: tuple[str, ...], evidence: dict[str, Evidence]) -> Gate:
    """Assess structured acceptance evidence, never infer success from prose."""
    if (not _issues(required) or not required or len(set(required)) != len(required)
            or type(evidence) is not dict or len(evidence) > 16
            or any(type(k) is not str or k not in required or not isinstance(v, Evidence)
                   for k, v in evidence.items())):
        return Gate.BLOCKED
    if any(v is Evidence.FAIL for v in evidence.values()):
        return Gate.INCOMPLETE
    if any(evidence.get(k) is not Evidence.PASS for k in required):
        return Gate.VERIFY
    return Gate.DELIVER
