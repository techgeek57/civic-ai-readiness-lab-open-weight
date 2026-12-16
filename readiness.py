"""Deterministic educational screening for proposed public-sector AI use cases."""

from __future__ import annotations

_REQUIRED_BOOLEAN_FIELDS = (
    "contains_sensitive_data",
    "makes_adverse_decision",
    "human_review",
    "source_verified",
)


def evaluate_use_case(scenario: dict) -> dict:
    """Screen a proposed AI use case and return a deterministic readiness result.

    READY_FOR_PILOT is an educational screening result, not authorization to
    deploy.
    """
    if not isinstance(scenario, dict):
        return {
            "status": "NOT_READY",
            "reasons": [
                "The scenario must be a dictionary containing the five required fields."
            ],
            "recommended_actions": [
                "Provide a dictionary scenario with title, contains_sensitive_data, "
                "makes_adverse_decision, human_review, and source_verified.",
                "Do not deploy the proposed use case until it passes screening and "
                "receives formal authorization.",
            ],
        }

    missing_fields = [
        field
        for field in ("title", *_REQUIRED_BOOLEAN_FIELDS)
        if field not in scenario
    ]

    invalid_fields: list[str] = []
    if "title" in scenario:
        title = scenario["title"]
        if not isinstance(title, str) or not title.strip():
            invalid_fields.append("title must be a nonempty string")

    for field in _REQUIRED_BOOLEAN_FIELDS:
        if field in scenario and type(scenario[field]) is not bool:
            invalid_fields.append(
                f"{field} must be a strict boolean (true or false)"
            )

    if missing_fields or invalid_fields:
        reasons: list[str] = []
        recommended_actions: list[str] = []

        if missing_fields:
            reasons.append(
                "Missing required field(s): " + ", ".join(missing_fields) + "."
            )
            recommended_actions.append(
                "Add all required fields: title, contains_sensitive_data, "
                "makes_adverse_decision, human_review, and source_verified."
            )

        if invalid_fields:
            reasons.append(
                "Invalid field value(s): " + "; ".join(invalid_fields) + "."
            )
            recommended_actions.append(
                "Correct the invalid field values and evaluate the scenario again."
            )

        recommended_actions.append(
            "Do not deploy the proposed use case until it passes screening and "
            "receives formal authorization."
        )
        return {
            "status": "NOT_READY",
            "reasons": reasons,
            "recommended_actions": recommended_actions,
        }

    contains_sensitive_data = scenario["contains_sensitive_data"]
    makes_adverse_decision = scenario["makes_adverse_decision"]
    human_review = scenario["human_review"]
    source_verified = scenario["source_verified"]

    blocking_reasons: list[str] = []
    blocking_actions: list[str] = []

    if makes_adverse_decision:
        blocking_reasons.append(
            "The AI makes or materially informs an adverse decision."
        )
        blocking_actions.append(
            "Stop the proposal: do not use AI to make adverse decisions; assign "
            "decisions to an authorized human decision-maker."
        )

    if contains_sensitive_data and not human_review:
        blocking_reasons.append(
            "Sensitive data would be processed without human review."
        )
        blocking_actions.append(
            "Stop the proposal: add meaningful human review before processing "
            "sensitive data, or remove the sensitive data."
        )

    if blocking_reasons:
        blocking_actions.append(
            "Revise the proposal and do not deploy it until the blocking issues "
            "are resolved and formal authorization is obtained."
        )
        return {
            "status": "NOT_READY",
            "reasons": blocking_reasons,
            "recommended_actions": blocking_actions,
        }

    review_reasons: list[str] = []
    review_actions: list[str] = []

    if contains_sensitive_data and human_review:
        review_reasons.append(
            "Sensitive data is present; human review is enabled, but additional "
            "safeguards are required before a pilot."
        )
        review_actions.append(
            "Complete privacy, security, data-minimization, and human-oversight "
            "reviews before considering a pilot."
        )

    if not source_verified:
        review_reasons.append("The proposal's sources are not verified.")
        review_actions.append(
            "Verify the sources and document their provenance before reconsidering "
            "the proposal."
        )

    if not human_review:
        review_reasons.append("Human review is disabled.")
        review_actions.append(
            "Enable meaningful human review with clear authority and escalation "
            "paths before reconsidering the proposal."
        )

    if review_reasons:
        review_actions.append(
            "Do not deploy the proposed use case until the review concerns are "
            "resolved and formal authorization is obtained."
        )
        return {
            "status": "REVIEW_REQUIRED",
            "reasons": review_reasons,
            "recommended_actions": review_actions,
        }

    return {
        "status": "READY_FOR_PILOT",
        "reasons": [
            "All required fields are valid.",
            "The proposal does not involve sensitive data or AI-made adverse decisions.",
            "Human review is enabled and sources are verified.",
            "READY_FOR_PILOT is an educational screening result, not authorization "
            "to deploy.",
        ],
        "recommended_actions": [
            "Obtain independent governance, privacy, security, and legal review "
            "before any deployment decision.",
            "Maintain human review and source verification throughout any future pilot.",
            "Treat READY_FOR_PILOT as an educational screening outcome, not "
            "authorization to deploy.",
        ],
    }
