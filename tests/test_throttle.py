import unittest

from run_throttled import paced_workday_http_json


class WorkdayThrottleTests(unittest.TestCase):
    def test_workday_calls_are_spaced_but_other_ats_calls_are_not(self):
        now = [100.0]
        sleeps = []
        calls = []

        def fake_http(url, payload=None, retries=2, headers=None, timeout=25):
            calls.append(url)
            return {"url": url}

        paced = paced_workday_http_json(
            fake_http,
            delay_seconds=2.5,
            sleep=lambda seconds: (sleeps.append(seconds), setattr(now, "x", now.__setitem__(0, now[0] + seconds))),
            clock=lambda: now[0],
        )

        paced("https://boards.greenhouse.io/acme/jobs")
        paced("https://acme.wd5.myworkdayjobs.com/wday/cxs/acme/Careers/jobs")
        paced("https://acme.wd5.myworkdayjobs.com/wday/cxs/acme/Careers/job/1")

        self.assertEqual(len(calls), 3)
        self.assertEqual(len(sleeps), 1)
        self.assertAlmostEqual(sleeps[0], 2.5)


if __name__ == "__main__":
    unittest.main()
