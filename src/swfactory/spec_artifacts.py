"""Fail-closed evidence contract for the split specification stage."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass

PRODUCT = "PRODUCT.md"
TECH = "TECH.md"
BINDING = "spec-artifacts.json"
_SHA256 = re.compile(r"^[a-f0-9]{64}$")


class SpecArtifactError(ValueError):
    """Raised when split spec evidence is absent, empty, or no longer bound."""


@dataclass(frozen=True)
class SpecArtifacts:
    product: str
    tech: str
    product_sha256: str
    tech_sha256: str

    @classmethod
    def create(cls, product: str, tech: str) -> SpecArtifacts:
        _nonempty(PRODUCT, product)
        _nonempty(TECH, tech)
        return cls(product, tech, _digest(product), _digest(tech))

    def binding(self) -> str:
        return (
            "{\n"
            '  "schema_version": 1,\n'
            f'  "product_sha256": "{self.product_sha256}",\n'
            f'  "tech_sha256": "{self.tech_sha256}"\n'
            "}\n"
        )


def validate(product: str | None, tech: str | None, binding: str | None) -> SpecArtifacts:
    """Verify all split documents and their digest binding before downstream use."""
    if product is None:
        raise SpecArtifactError(f"missing {PRODUCT}")
    if tech is None:
        raise SpecArtifactError(f"missing {TECH}")
    artifacts = SpecArtifacts.create(product, tech)
    if binding is None:
        raise SpecArtifactError(f"missing {BINDING}")
    import json

    try:
        data = json.loads(binding)
    except (TypeError, ValueError) as exc:
        raise SpecArtifactError(f"invalid {BINDING}") from exc
    if not isinstance(data, dict) or set(data) != {"schema_version", "product_sha256", "tech_sha256"}:
        raise SpecArtifactError(f"invalid {BINDING}")
    if data.get("schema_version") != 1:
        raise SpecArtifactError(f"invalid {BINDING}")
    for key, expected in (("product_sha256", artifacts.product_sha256), ("tech_sha256", artifacts.tech_sha256)):
        observed = data.get(key)
        if not isinstance(observed, str) or not _SHA256.fullmatch(observed) or observed != expected:
            raise SpecArtifactError(f"{BINDING} digest mismatch for {key.removesuffix('_sha256')}")
    return artifacts


def _nonempty(name: str, value: str) -> None:
    if not value.strip():
        raise SpecArtifactError(f"empty {name}")


def _digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()
