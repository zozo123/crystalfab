from __future__ import annotations

import pytest

from swfactory.spec_artifacts import BINDING, PRODUCT, TECH, SpecArtifactError, SpecArtifacts, validate


def test_split_spec_artifacts_validate_with_digest_binding() -> None:
    artifacts = SpecArtifacts.create("# PRODUCT.md\nbehavior\n", "# TECH.md\narchitecture\n")
    assert validate(artifacts.product, artifacts.tech, artifacts.binding()) == artifacts


@pytest.mark.parametrize(
    ("product", "tech", "binding", "message"),
    [
        (None, "# TECH.md\nbody\n", "{}", f"missing {PRODUCT}"),
        ("# PRODUCT.md\nbody\n", "   \n", "{}", f"empty {TECH}"),
        ("# PRODUCT.md\nbody\n", "# TECH.md\nbody\n", None, f"missing {BINDING}"),
    ],
)
def test_split_spec_artifacts_fail_closed_when_missing_or_empty(product, tech, binding, message) -> None:
    with pytest.raises(SpecArtifactError, match=message):
        validate(product, tech, binding)


def test_split_spec_artifacts_fail_closed_when_digest_mismatches() -> None:
    artifacts = SpecArtifacts.create("# PRODUCT.md\nbehavior\n", "# TECH.md\narchitecture\n")
    with pytest.raises(SpecArtifactError, match="digest mismatch"):
        validate("# PRODUCT.md\ntampered\n", artifacts.tech, artifacts.binding())
