"""Durable, advisory-only memories of repairs for recurring failures.

This store retains observations that may inform later search.  It deliberately
contains no gate, capability, mutation, or promotion state: callers must still
obtain all evidence and authority through the ordinary lifecycle.
"""

from __future__ import annotations

import fcntl
import json
import math
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from swfactory.canonical import atomic_json, json_digest, require_sha256, restrict_dir
from swfactory.security_contract import redact


class FailureMemoryError(RuntimeError):
    """A failure-memory record is malformed or cannot be safely retained."""


@dataclass(frozen=True)
class FailureRecord:
    """A retained repair observation, indexed only by its canonical signature."""

    failure: dict[str, Any]
    strategies_tried: tuple[str, ...]
    evidence: tuple[str, ...]
    successful_repair_class: str | None
    cost: float
    latency_seconds: float
    schema_version: int = 1

    @property
    def signature(self) -> str:
        return canonical_failure_signature(self.failure)

    def to_dict(self) -> dict[str, Any]:
        document = asdict(self)
        # Signature is derived from the raw failure so lookup resolves; the stored
        # payload is redacted so captured command/error text cannot retain secrets.
        document["failure"] = redact(self.failure)
        document["signature"] = self.signature
        return document


def canonical_failure_signature(failure: dict[str, Any]) -> str:
    """Return a stable SHA-256 signature for JSON-compatible failure facts."""
    if not isinstance(failure, dict) or not failure:
        raise FailureMemoryError("failure must be a nonempty object")
    try:
        return json_digest(failure)
    except (TypeError, ValueError) as exc:
        raise FailureMemoryError("failure must be JSON-compatible") from exc


class FailureMemory:
    """Filesystem-backed map from failure signature to advisory repair records."""

    def __init__(self, root: Path) -> None:
        self.root = root.resolve()

    def record(self, record: FailureRecord) -> FailureRecord:
        _validate_record(record)
        path = self._path(record.signature)
        lock_path = path.with_suffix(".lock")
        with lock_path.open("a+", encoding="utf-8") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            records = list(self.lookup(record.failure))
            stored = FailureRecord(
                failure=redact(record.failure),
                strategies_tried=record.strategies_tried,
                evidence=record.evidence,
                successful_repair_class=record.successful_repair_class,
                cost=record.cost,
                latency_seconds=record.latency_seconds,
                schema_version=record.schema_version,
            )
            if stored not in records:
                records.append(stored)
            atomic_json(
                path,
                {"schema_version": 1, "signature": record.signature, "records": [item.to_dict() for item in records]},
            )
        restrict_dir(self.root)
        return record

    def lookup(self, failure: dict[str, Any]) -> tuple[FailureRecord, ...]:
        signature = canonical_failure_signature(failure)
        path = self._path(signature, create=False)
        if not path.exists():
            return ()
        try:
            document = json.loads(path.read_text(encoding="utf-8"))
            if document.get("signature") != signature or document.get("schema_version") != 1:
                raise FailureMemoryError("failure memory identity mismatch")
            records = tuple(_record_from_dict(item, signature) for item in document["records"])
        except (OSError, TypeError, ValueError, KeyError) as exc:
            raise FailureMemoryError(f"malformed failure memory: {path}") from exc
        return records

    def recall_all(self) -> tuple[FailureRecord, ...]:
        """Every retained record, validated, in signature order.

        Advisory recall for operator surfaces: malformed retained state raises
        ``FailureMemoryError`` rather than being silently skipped, so a corrupt
        store is reported instead of masquerading as an empty prior.
        """
        if not self.root.is_dir():
            return ()
        records: list[FailureRecord] = []
        for path in sorted(self.root.glob("*.json")):
            token = path.stem
            if len(token) != 64 or any(char not in "0123456789abcdef" for char in token):
                raise FailureMemoryError(f"malformed failure memory: {path}")
            try:
                document = json.loads(path.read_text(encoding="utf-8"))
                signature = f"sha256:{token}"
                if document.get("signature") != signature or document.get("schema_version") != 1:
                    raise FailureMemoryError("failure memory identity mismatch")
                records.extend(_record_from_dict(item, signature) for item in document["records"])
            except FailureMemoryError:
                raise
            except (OSError, TypeError, ValueError, KeyError) as exc:
                raise FailureMemoryError(f"malformed failure memory: {path}") from exc
        return tuple(records)

    def _path(self, signature: str, *, create: bool = True) -> Path:
        token = signature.removeprefix("sha256:")
        if len(token) != 64 or any(char not in "0123456789abcdef" for char in token):
            raise FailureMemoryError("invalid failure signature")
        if create:
            self.root.mkdir(parents=True, exist_ok=True)
            restrict_dir(self.root)
        return self.root / f"{token}.json"


def _record_from_dict(document: object, expected_signature: str) -> FailureRecord:
    if not isinstance(document, dict):
        raise FailureMemoryError("failure memory record must be an object")
    record = FailureRecord(
        failure=document["failure"],
        strategies_tried=tuple(document["strategies_tried"]),
        evidence=tuple(document["evidence"]),
        successful_repair_class=document["successful_repair_class"],
        cost=document["cost"],
        latency_seconds=document["latency_seconds"],
        schema_version=document.get("schema_version", 1),
    )
    _validate_record(record)
    if document.get("signature") != expected_signature:
        raise FailureMemoryError("failure memory record signature mismatch")
    return record


def _validate_record(record: FailureRecord) -> None:
    canonical_failure_signature(record.failure)
    # A bare string is iterable character-by-character; without the tuple check,
    # strategies_tried="repair" would be retained as six one-letter strategies.
    if (
        not isinstance(record.strategies_tried, tuple)
        or not record.strategies_tried
        or any(not isinstance(item, str) or not item for item in record.strategies_tried)
    ):
        raise FailureMemoryError("strategies_tried must contain nonempty strings")
    if not isinstance(record.evidence, tuple):
        raise FailureMemoryError("evidence must contain sha256 digests")
    for item in record.evidence:
        if not isinstance(item, str):
            raise FailureMemoryError("evidence must contain sha256 digests")
        require_sha256(item, field="evidence", error=FailureMemoryError)
    if record.successful_repair_class is not None and not isinstance(record.successful_repair_class, str):
        raise FailureMemoryError("successful_repair_class must be a string or null")
    # bool is an int subclass and NaN compares false against every bound, so both
    # would otherwise be retained as cost/latency evidence.
    for field, value in (("cost", record.cost), ("latency_seconds", record.latency_seconds)):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
            raise FailureMemoryError(f"{field} must be a finite nonnegative number")
