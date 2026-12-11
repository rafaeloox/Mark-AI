"""Canonical model catalog and deny-by-default development policy."""
from dataclasses import dataclass
from enum import Enum, IntEnum
from types import MappingProxyType


class Effort(IntEnum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    EXPERIMENTAL = 4


class Audience(Enum):
    INDIVIDUAL = "individual"
    PROFESSIONAL = "professional"
    ORGANIZATION = "organization"
    RESEARCH = "research"
    INTERNAL = "internal"


@dataclass(frozen=True)
class ModelSpec:
    name: str
    specialty: str
    capabilities: frozenset[str]
    individual: bool
    max_effort: Effort = Effort.HIGH


MODELS = MappingProxyType({spec.name: spec for spec in (
    ModelSpec("Neko", "General intelligence", frozenset({"general", "documents", "education", "general_coding"}), True),
    ModelSpec("Isaac", "Science and mathematics", frozenset({"scientific_research", "exact_math"}), False, Effort.EXPERIMENTAL),
    ModelSpec("Ravena", "Computing and defensive security", frozenset({"software_engineering", "defensive_research"}), False),
    ModelSpec("Minnie", "Industrial and physical intelligence", frozenset({"industrial_design", "simulation"}), False, Effort.EXPERIMENTAL),
    ModelSpec("Pew", "Visual intelligence", frozenset({"image_generation", "image_editing"}), True),
    ModelSpec("Lily", "Acoustic and linguistic intelligence", frozenset({"audio", "music", "translation"}), True),
    ModelSpec("Popcorn", "Advanced media intelligence", frozenset({"video", "media_editing", "object_recognition"}), True),
)})


@dataclass(frozen=True)
class Grant:
    model: str
    capability: str
    max_effort: Effort


@dataclass(frozen=True)
class Principal:
    # Must be constructed by a trusted identity layer, not from model output.
    tenant: str
    subject: str
    audience: Audience
    grants: frozenset[Grant] = frozenset()
    laboratory: bool = False


@dataclass(frozen=True)
class Request:
    tenant: str
    model: str
    capability: str
    effort: Effort


@dataclass(frozen=True)
class PolicyDecision:
    allowed: bool
    reason: str


def authorize(principal: Principal, request: Request) -> PolicyDecision:
    """Authorize a declared capability, not a tool action or model release."""
    deny = lambda reason: PolicyDecision(False, reason)
    if not isinstance(principal, Principal) or not isinstance(request, Request):
        return deny("invalid_contract")
    if (not isinstance(principal.tenant, str) or not principal.tenant.strip()
            or not isinstance(principal.subject, str) or not principal.subject.strip()
            or not isinstance(request.tenant, str) or request.tenant != principal.tenant
            or not isinstance(principal.audience, Audience)):
        return deny("identity_or_tenant")
    if not isinstance(request.model, str) or not isinstance(request.capability, str):
        return deny("invalid_contract")
    spec = MODELS.get(request.model)
    if spec is None or request.capability not in spec.capabilities:
        return deny("unknown_capability")
    if not isinstance(request.effort, Effort) or request.effort > spec.max_effort:
        return deny("effort_limit")
    if principal.audience is Audience.INDIVIDUAL and not spec.individual:
        return deny("restricted_model")
    if request.effort is Effort.EXPERIMENTAL and not (
        principal.laboratory is True and principal.audience in {Audience.RESEARCH, Audience.INTERNAL}
    ):
        return deny("laboratory_required")
    if not isinstance(principal.grants, frozenset):
        return deny("invalid_grants")
    if not any(isinstance(g, Grant) and g.model == request.model and g.capability == request.capability
               and isinstance(g.max_effort, Effort) and g.max_effort >= request.effort
               for g in principal.grants):
        return deny("grant_required")
    return PolicyDecision(True, "explicit_grant")
