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
