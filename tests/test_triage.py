from swfactory.triage import Outcome, classify


def test_classifies_each_outcome() -> None:
    assert (
        classify(title="Fix parser", body="Reproduce with x. Done when test passes.", labels=[]).outcome
        is Outcome.READY_TO_IMPLEMENT
    )
    assert (
        classify(title="Improve onboarding", body="Users struggle with setup.", labels=["needs-spec"]).outcome
        is Outcome.READY_TO_SPEC
    )
    assert classify(title="Fix it", body="", labels=[]).outcome is Outcome.NEEDS_INFO
    assert (
        classify(title="Fix parser", body="Reproduce with x. Done when test passes.", labels=["blocked"]).outcome
        is Outcome.WAIT_TO_IMPLEMENT
    )


def test_unknown_or_high_ambiguity_fails_closed() -> None:
    result = classify(
        title="Fix parser",
        body="Reproduce with x. Done when test passes.",
        labels=[],
        size="small",
        ambiguity="unknown",
    )
    assert result.outcome is Outcome.NEEDS_INFO
    assert result.reasons == ("ambiguity_unknown",)

    assert classify(title="Fix parser", body="Clear steps.", labels=[], ambiguity="high").outcome is Outcome.NEEDS_INFO


def test_needs_info_wins_over_wait_label_and_unknown_signals_fail_closed() -> None:
    assert classify(title="", body="", labels=["blocked"]).outcome is Outcome.NEEDS_INFO
    assert classify(title="x", body="y", labels=["blocked"], ambiguity="high").outcome is Outcome.NEEDS_INFO
    assert classify(title="x", body="y", labels=[], ambiguity="moderate").outcome is Outcome.NEEDS_INFO  # type: ignore[arg-type]
    assert classify(title="x", body="y", labels=[], size="xl").outcome is Outcome.NEEDS_INFO  # type: ignore[arg-type]


def test_malformed_intake_fails_closed_instead_of_crashing() -> None:
    assert classify(title=None, body="y", labels=[]).outcome is Outcome.NEEDS_INFO  # type: ignore[arg-type]
    assert classify(title="x", body="y", labels="blocked").outcome is Outcome.NEEDS_INFO  # type: ignore[arg-type]
    assert classify(title="x", body="y", labels=[None]).outcome is Outcome.NEEDS_INFO  # type: ignore[list-item]
    assert classify(title="x", body="y", labels=[42]).reasons == ("unrecognized_signal",)  # type: ignore[list-item]
