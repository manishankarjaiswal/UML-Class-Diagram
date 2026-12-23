"""Run with: python3 -m unittest"""

import io
import unittest
from contextlib import redirect_stdout

from api_server import ApiServer
from fixed_window import FixedWindow
from main import main
from rate_limiter import RateLimiter
from request import Request
from sliding_window import SlidingWindow
from token_bucket import TokenBucket

ALL_TYPES = (FixedWindow, SlidingWindow, TokenBucket)


def answers(limit, times):
    return "".join("Y" if limit.allow(time) else "n" for time in times)


class LimitTests(unittest.TestCase):
    def test_same_requests_get_different_answers(self):
        times = (50, 55, 58, 59, 61, 75, 110)
        expected = {
            FixedWindow: "YYYnYYY",
            SlidingWindow: "YYYnnnY",
            TokenBucket: "YYYnnYY",
        }
        for limit_type, answer in expected.items():
            with self.subTest(limit_type=limit_type.__name__):
                self.assertEqual(answers(limit_type(3, 60), times), answer)

    def test_everyone_stops_a_sudden_burst(self):
        for limit_type in ALL_TYPES:
            with self.subTest(limit_type=limit_type.__name__):
                self.assertEqual(answers(limit_type(3, 60), [5] * 6), "YYYnnn")

    def test_limit_is_full_again_after_a_long_wait(self):
        for limit_type in ALL_TYPES:
            with self.subTest(limit_type=limit_type.__name__):
                limit = limit_type(3, 60)
                answers(limit, [5] * 3)
                self.assertEqual(answers(limit, [500] * 4), "YYYn")

    def test_fixed_window_starts_again_at_the_edge(self):
        times = [59] * 3 + [60] * 4
        self.assertEqual(answers(FixedWindow(3, 60), times), "YYYYYYn")

    def test_sliding_window_does_not_have_the_edge_problem(self):
        times = [59] * 3 + [60] * 3
        self.assertEqual(answers(SlidingWindow(3, 60), times), "YYYnnn")

    def test_sliding_window_forgets_a_request_after_exactly_60_seconds(self):
        self.assertEqual(answers(SlidingWindow(1, 60), (10, 69.9, 70)), "YnY")

    def test_rejected_requests_are_not_counted(self):
        self.assertEqual(answers(SlidingWindow(1, 60), (0, 30, 60)), "YnY")

    def test_token_bucket_gives_one_token_every_20_seconds(self):
        times = [0, 0, 0, 19.9, 20, 20, 40]
        self.assertEqual(answers(TokenBucket(3, 60), times), "YYYnYnY")

    def test_rounding_does_not_refuse_a_full_token(self):
        times = [3, 27, 28, 48, 54, 56, 67]  # Exactly one token is ready at 67
        self.assertEqual(answers(TokenBucket(3, 60), times), "YYYYYnY")

    def test_limit_works_with_other_numbers(self):
        times = [0, 0, 0, 4, 5, 10, 10, 10]
        expected = {
            FixedWindow: "YYnnnYYn",
            SlidingWindow: "YYnnnYYn",
            TokenBucket: "YYnnYYnn",
        }
        for limit_type, answer in expected.items():
            with self.subTest(limit_type=limit_type.__name__):
                self.assertEqual(answers(limit_type(2, 10), times), answer)

    def test_asking_again_and_again_does_not_delay_the_next_token(self):
        times = [0, 0, 0, *range(1, 21)]
        expected = "YYY" + "n" * 19 + "Y"
        self.assertEqual(answers(TokenBucket(3, 60), times), expected)


class RateLimiterTests(unittest.TestCase):
    def test_every_user_has_their_own_limit(self):
        limiter = RateLimiter(FixedWindow, 1, 60)
        self.assertTrue(limiter.allow(Request("Asha", 0)))
        self.assertFalse(limiter.allow(Request("Asha", 1)))
        self.assertTrue(limiter.allow(Request("Ravi", 1)))

    def test_limiter_passes_its_numbers_to_the_limit(self):
        limiter = RateLimiter(SlidingWindow, 2, 10)
        times = (0, 0, 9, 10)
        allowed = [limiter.allow(Request("Asha", time)) for time in times]
        self.assertEqual(allowed, [True, True, False, True])

    def test_limits_must_be_more_than_zero(self):
        for max_requests, seconds in ((0, 60), (-1, 60), (3, 0), (3, -1)):
            with self.subTest(max_requests=max_requests, seconds=seconds):
                with self.assertRaises(ValueError):
                    RateLimiter(FixedWindow, max_requests, seconds)

    def test_server_answers_200_or_429(self):
        server = ApiServer(RateLimiter(TokenBucket, 1, 60))
        self.assertEqual(server.handle(Request("Asha", 0)), 200)
        self.assertEqual(server.handle(Request("Asha", 1)), 429)

    def test_demo_runs(self):
        output = io.StringIO()
        with redirect_stdout(output):
            main()
        expected = "SlidingWindow  200  200  200  429  429  429  200"
        self.assertIn(expected, output.getvalue())


if __name__ == "__main__":
    unittest.main()
