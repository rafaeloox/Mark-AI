import unittest
from dataclasses import replace

from mark_core.cognition.intent import Evidence, Gate, Intent, Risk, assess, assess_delivery


class IntentTests(unittest.TestCase):
    def test_clear_and_delegated(self):
        self.assertIs(assess(Intent(True)), Gate.READY)
        self.assertIs(assess(Intent(True, decision_needed=True, decision_delegated=True)), Gate.READY)

    def test_uncertainty_never_becomes_permission(self):
        for intent in (Intent(False), Intent(True, missing=("Target file",)),
                       Intent(True, conflicts=("Conflicting outputs",)),
                       Intent(True, decision_needed=True),
                       Intent(False, decision_needed=True, decision_delegated=True)):
            self.assertIs(assess(intent), Gate.CLARIFY)

    def test_risk_and_irreversibility(self):
        for intent in (Intent(True, risk=Risk.ELEVATED), Intent(True, irreversible=True),
                       Intent(True, risk=Risk.ELEVATED, decision_needed=True, decision_delegated=True)):
            self.assertIs(assess(intent), Gate.APPROVAL_REQUIRED)
        self.assertIs(assess(Intent(False, risk=Risk.PROHIBITED)), Gate.BLOCKED)
        self.assertIs(assess(Intent(False, risk=Risk.ELEVATED)), Gate.CLARIFY)

    def test_malformed_contract(self):
        base = Intent(True)
        for intent in (None, replace(base, understood=1), replace(base, risk="low"),
                       replace(base, missing=["x"]), replace(base, missing=(" ",)),
                       replace(base, conflicts=("x"*513,)), replace(base, missing=("x",)*17)):
            self.assertIs(assess(intent), Gate.BLOCKED)

    def test_delivery_evidence(self):
        criteria = ("format", "accuracy")
        self.assertIs(assess_delivery(criteria, {"format": Evidence.PASS}), Gate.VERIFY)
        self.assertIs(assess_delivery(criteria, {"format": Evidence.UNKNOWN}), Gate.VERIFY)
        self.assertIs(assess_delivery(criteria, {"accuracy": Evidence.FAIL}), Gate.INCOMPLETE)
        self.assertIs(assess_delivery(criteria, {k: Evidence.PASS for k in criteria}), Gate.DELIVER)

    def test_delivery_rejects_invalid_evidence(self):
        for criteria, evidence in (((), {}), (("a", "a"), {}), (("a",), {"a": True}),
                                   (("a",), {"other": Evidence.PASS}), (["a"], {})):
            self.assertIs(assess_delivery(criteria, evidence), Gate.BLOCKED)
