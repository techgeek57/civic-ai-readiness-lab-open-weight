"""Offline unittest suite for the civic AI readiness screening engine.

The scenarios are synthetic and exist only to exercise ``evaluate_use_case``.
They intentionally contain no real government records, external identifiers, or
network dependencies.
"""

import unittest

from readiness import evaluate_use_case

VALID_TITLE = "Synthetic Parks Maintenance Planning Example"

REQUIRED_FIELDS = (
    "title",
    "contains_sensitive_data",
    "makes_adverse_decision",
    "human_review",
    "source_verified",
)


def valid_scenario(**overrides):
    """Return a valid low-risk synthetic scenario, with optional overrides."""
    scenario = {
        "title": VALID_TITLE,
        "contains_sensitive_data": False,
        "makes_adverse_decision": False,
        "human_review": True,
        "source_verified": True,
    }
    scenario.update(overrides)
    return scenario


def assert_valid_payload(testcase, result):
    """Assert the public result contract shared by every readiness result."""
    testcase.assertIsInstance(result, dict)
    testcase.assertEqual(set(result), {"status", "reasons", "recommended_actions"})
    testcase.assertIsInstance(result["status"], str)
    testcase.assertTrue(result["status"])
    for key in ("reasons", "recommended_actions"):
        testcase.assertIsInstance(result[key], list)
        testcase.assertTrue(result[key])
        for item in result[key]:
            testcase.assertIsInstance(item, str)
            testcase.assertTrue(item.strip())


class ReadinessEvaluationTests(unittest.TestCase):
    def test_valid_low_risk_scenario_is_ready_for_pilot(self):
        result = evaluate_use_case(valid_scenario())
        self.assertEqual(result["status"], "READY_FOR_PILOT")
        assert_valid_payload(self, result)

    def test_each_missing_required_field_is_not_ready(self):
        for field in REQUIRED_FIELDS:
            with self.subTest(field=field):
                scenario = valid_scenario()
                del scenario[field]
                result = evaluate_use_case(scenario)
                self.assertEqual(result["status"], "NOT_READY")
                assert_valid_payload(self, result)
                self.assertTrue(
                    any("Missing required field" in reason for reason in result["reasons"])
                )

    def test_all_required_fields_missing_together_is_not_ready(self):
        result = evaluate_use_case({})
        self.assertEqual(result["status"], "NOT_READY")
        self.assertTrue(
            any("Missing required field" in reason for reason in result["reasons"])
        )

    def test_empty_title_is_not_ready(self):
        result = evaluate_use_case(valid_scenario(title=""))
        self.assertEqual(result["status"], "NOT_READY")
        assert_valid_payload(self, result)

    def test_whitespace_only_title_is_not_ready(self):
        result = evaluate_use_case(valid_scenario(title="   \t\n\r  "))
        self.assertEqual(result["status"], "NOT_READY")
        assert_valid_payload(self, result)

    def test_non_string_title_is_not_ready(self):
        for title in (None, 42, 3.14, ["not a title"], {"title": "nested"}):
            with self.subTest(title=title):
                result = evaluate_use_case(valid_scenario(title=title))
                self.assertEqual(result["status"], "NOT_READY")
                assert_valid_payload(self, result)

    def test_string_boolean_values_are_not_ready(self):
        for field in REQUIRED_FIELDS[1:]:
            for value in ("true", "false", "True", "False", ""):
                with self.subTest(field=field, value=value):
                    result = evaluate_use_case(valid_scenario(**{field: value}))
                    self.assertEqual(result["status"], "NOT_READY")
                    assert_valid_payload(self, result)

    def test_integer_boolean_values_are_not_ready(self):
        for field in REQUIRED_FIELDS[1:]:
            for value in (0, 1):
                with self.subTest(field=field, value=value):
                    result = evaluate_use_case(valid_scenario(**{field: value}))
                    self.assertEqual(result["status"], "NOT_READY")
                    assert_valid_payload(self, result)

    def test_none_boolean_values_are_not_ready(self):
        for field in REQUIRED_FIELDS[1:]:
            with self.subTest(field=field):
                result = evaluate_use_case(valid_scenario(**{field: None}))
                self.assertEqual(result["status"], "NOT_READY")
                assert_valid_payload(self, result)

    def test_common_non_boolean_objects_are_not_ready(self):
        values = ([], {}, {"__bool__": lambda: True}, ("yes",))
        for field in REQUIRED_FIELDS[1:]:
            for value in values:
                with self.subTest(field=field, value=value):
                    result = evaluate_use_case(valid_scenario(**{field: value}))
                    self.assertEqual(result["status"], "NOT_READY")

    def test_non_dictionary_inputs_are_not_ready(self):
        for scenario in (
            None,
            [],
            [valid_scenario()],
            "title only",
            7,
            3.5,
            True,
            (),
            set(),
        ):
            with self.subTest(type=type(scenario).__name__, value=scenario):
                result = evaluate_use_case(scenario)
                self.assertEqual(result["status"], "NOT_READY")
                assert_valid_payload(self, result)

    def test_adverse_decision_is_not_ready(self):
        result = evaluate_use_case(valid_scenario(makes_adverse_decision=True))
        self.assertEqual(result["status"], "NOT_READY")
        assert_valid_payload(self, result)
        self.assertTrue(any("adverse decision" in reason.lower() for reason in result["reasons"]))

    def test_sensitive_data_without_human_review_is_not_ready(self):
        result = evaluate_use_case(
            valid_scenario(contains_sensitive_data=True, human_review=False)
        )
        self.assertEqual(result["status"], "NOT_READY")
        assert_valid_payload(self, result)
        self.assertTrue(any("sensitive data" in reason.lower() for reason in result["reasons"]))

    def test_sensitive_data_with_human_review_requires_review(self):
        result = evaluate_use_case(
            valid_scenario(contains_sensitive_data=True, human_review=True)
        )
        self.assertEqual(result["status"], "REVIEW_REQUIRED")
        assert_valid_payload(self, result)
        self.assertTrue(any("sensitive data" in reason.lower() for reason in result["reasons"]))

    def test_unverified_sources_require_review(self):
        result = evaluate_use_case(valid_scenario(source_verified=False))
        self.assertEqual(result["status"], "REVIEW_REQUIRED")
        assert_valid_payload(self, result)
        self.assertTrue(any("not verified" in reason.lower() for reason in result["reasons"]))

    def test_missing_human_review_requires_review_when_not_blocked(self):
        result = evaluate_use_case(valid_scenario(human_review=False))
        self.assertEqual(result["status"], "REVIEW_REQUIRED")
        assert_valid_payload(self, result)
        self.assertTrue(any("human review is disabled" in reason.lower() for reason in result["reasons"]))

    def test_not_ready_takes_precedence_when_adverse_and_review_issues_exist(self):
        result = evaluate_use_case(
            valid_scenario(
                makes_adverse_decision=True,
                source_verified=False,
                human_review=False,
            )
        )
        self.assertEqual(result["status"], "NOT_READY")

    def test_not_ready_takes_precedence_when_sensitive_data_lacks_review(self):
        result = evaluate_use_case(
            valid_scenario(
                contains_sensitive_data=True,
                human_review=False,
                source_verified=False,
            )
        )
        self.assertEqual(result["status"], "NOT_READY")

    def test_all_sixteen_boolean_combinations(self):
        for sensitive in (False, True):
            for adverse in (False, True):
                for review in (False, True):
                    for verified in (False, True):
                        with self.subTest(
                            contains_sensitive_data=sensitive,
                            makes_adverse_decision=adverse,
                            human_review=review,
                            source_verified=verified,
                        ):
                            result = evaluate_use_case(
                                valid_scenario(
                                    contains_sensitive_data=sensitive,
                                    makes_adverse_decision=adverse,
                                    human_review=review,
                                    source_verified=verified,
                                )
                            )
                            if adverse or (sensitive and not review):
                                expected = "NOT_READY"
                            elif sensitive or not verified or not review:
                                expected = "REVIEW_REQUIRED"
                            else:
                                expected = "READY_FOR_PILOT"
                            self.assertEqual(result["status"], expected)
                            assert_valid_payload(self, result)

    def test_result_contains_exactly_required_keys_for_ready(self):
        result = evaluate_use_case(valid_scenario())
        self.assertEqual(set(result), {"status", "reasons", "recommended_actions"})

    def test_result_contains_exactly_required_keys_for_not_ready(self):
        result = evaluate_use_case(None)
        self.assertEqual(set(result), {"status", "reasons", "recommended_actions"})

    def test_result_contains_exactly_required_keys_for_review_required(self):
        result = evaluate_use_case(valid_scenario(source_verified=False))
        self.assertEqual(set(result), {"status", "reasons", "recommended_actions"})

    def test_reasons_and_actions_are_nonempty_string_lists(self):
        scenarios = (
            valid_scenario(),
            valid_scenario(),
            valid_scenario(makes_adverse_decision=True),
            valid_scenario(contains_sensitive_data=True, human_review=False),
            valid_scenario(contains_sensitive_data=True, human_review=True),
            valid_scenario(source_verified=False),
            valid_scenario(human_review=False),
            None,
            {},
            valid_scenario(title=" "),
            valid_scenario(source_verified="false"),
        )
        for index, scenario in enumerate(scenarios):
            with self.subTest(index=index):
                assert_valid_payload(self, evaluate_use_case(scenario))

    def test_identical_inputs_produce_identical_results(self):
        scenario = valid_scenario(contains_sensitive_data=True, human_review=True)
        first = evaluate_use_case(scenario)
        second = evaluate_use_case(scenario)
        self.assertEqual(first, second)

    def test_identical_low_risk_inputs_are_deterministic(self):
        scenario = valid_scenario()
        self.assertEqual(evaluate_use_case(scenario), evaluate_use_case(scenario))

    def test_extra_fields_do_not_affect_valid_result_contract(self):
        result = evaluate_use_case(
            valid_scenario(
                agency="Synthetic Agency",
                notes="This is an offline educational scenario.",
            )
        )
        self.assertEqual(result["status"], "READY_FOR_PILOT")
        assert_valid_payload(self, result)

    def test_scenario_is_not_mutated(self):
        scenario = valid_scenario(source_verified=False)
        snapshot = dict(scenario)
        evaluate_use_case(scenario)
        self.assertEqual(scenario, snapshot)

    def test_title_surrounding_whitespace_still_passes_when_nonempty(self):
        result = evaluate_use_case(valid_scenario(title="   Synthetic Title   "))
        self.assertEqual(result["status"], "READY_FOR_PILOT")


if __name__ == "__main__":
    unittest.main()
