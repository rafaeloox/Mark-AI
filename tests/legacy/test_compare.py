import io
import json
import unittest
from contextlib import redirect_stdout
from types import SimpleNamespace
from unittest.mock import patch

from mark_core.legacy.cli import compare, read_cases


class ComparisonTests(unittest.TestCase):
    def run_pair(self, wins):
        cases = list(read_cases("cryptography.jsonl"))
        args = SimpleNamespace(baseline_port=8000, candidate_port=8001, baseline="a",
                               candidate="b", baseline_mode="off", candidate_mode="on")
        replies = []
        for case, pair in zip(cases, wins, strict=True):
            for passed in pair:
                replies.append(case["expected"] if passed else "incorrect")
        output = io.StringIO()
        with patch("mark_core.legacy.cli.ask", side_effect=replies) as ask, redirect_stdout(output):
            status = compare(args)
        for index, case in enumerate(cases):
            self.assertEqual(ask.call_args_list[index * 2].args, (8000, "a", case["input"], "off"))
            self.assertEqual(ask.call_args_list[index * 2 + 1].args, (8001, "b", case["input"], "on"))
        rows = list(map(json.loads, output.getvalue().splitlines()))
        return status, rows[-1]["summary"]

    def test_net_gain_does_not_hide_regression(self):
        status, counts = self.run_pair([(True, False), (False, True), (False, True)])
        self.assertEqual(status, 1)
        self.assertEqual(counts, dict(gained=2, regressed=1, both_passed=0, both_failed=0))

    def test_unchanged_failure_is_visible(self):
        status, counts = self.run_pair([(True, True), (False, False), (False, True)])
        self.assertEqual(status, 0)
        self.assertEqual(counts, dict(gained=1, regressed=0, both_passed=1, both_failed=1))
