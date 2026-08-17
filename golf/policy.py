"""Capability declarations and fail-closed host classification."""
from __future__ import annotations
from dataclasses import dataclass
from enum import StrEnum
import os

class Classification(StrEnum):
    CANONICAL = "canonical"
    NON_CANONICAL = "non_canonical"
    UNENFORCEABLE = "unenforceable"
    DENIED = "denied"

@dataclass(frozen=True)
class HostCapabilities:
    process_group: bool = True
    descendant_cleanup: bool = True
    dns_control: bool = False
    localhost_control: bool = False
    unix_socket_control: bool = False
    inherited_descriptor_control: bool = True

    @classmethod
    def detect(cls) -> "HostCapabilities":
        return cls(process_group=hasattr(os, "killpg"), descendant_cleanup=hasattr(os, "killpg"), inherited_descriptor_control=True)

    def classification(self, required: tuple[str, ...] = ()) -> Classification:
        missing = [name for name in required if not getattr(self, name, False)]
        return Classification.CANONICAL if not missing else Classification.UNENFORCEABLE

@dataclass(frozen=True)
class CapabilityDecision:
    capability: str
    allowed: bool
    classification: Classification
    reason: str

def check_capability(policy, capability: str, host: HostCapabilities | None = None) -> CapabilityDecision:
    host = host or HostCapabilities.detect()
    declared = capability in policy.workspace or capability in policy.provider or capability in policy.local_services
    if capability.startswith("mcp:"):
        declared = any(server.get("server_id") == capability[4:] for server in policy.mcp)
    if not declared:
        return CapabilityDecision(capability, False, Classification.DENIED, "capability was not declared")
    required = {"process_group": ("process_group",), "descendants": ("descendant_cleanup",), "dns": ("dns_control",), "localhost": ("localhost_control",), "unix_socket": ("unix_socket_control",), "inherited_descriptor": ("inherited_descriptor_control",)}.get(capability, ())
    classification = host.classification(required)
    return CapabilityDecision(capability, classification == Classification.CANONICAL, classification, "declared capability" if classification == Classification.CANONICAL else "host control unavailable")
