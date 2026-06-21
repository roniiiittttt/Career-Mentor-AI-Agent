import unittest

from career_pilot.core.demo_engine import build_demo_report
from career_pilot.core.schemas import CareerRequest


class DemoEngineTests(unittest.TestCase):
    def setUp(self):
        self.request = CareerRequest(
            current_role="Business Analyst",
            target_role="Data Scientist",
            experience_years=2,
            weekly_hours=8,
            timeline_weeks=8,
            resume_text=(
                "Aarav Mehta\nBuilt SQL dashboards for 40 stakeholders and automated "
                "weekly reporting with Python. Ran an A/B test for onboarding."
            ),
        )

    def test_report_is_complete_and_bounded(self):
        report = build_demo_report(self.request)
        self.assertGreaterEqual(report.readiness_score, 0)
        self.assertLessEqual(report.readiness_score, 100)
        self.assertEqual(len(report.gaps), 4)
        self.assertEqual(len(report.sprint), 4)
        self.assertEqual(len(report.agent_trace), 5)
        self.assertEqual(report.mode, "demo")

    def test_plan_respects_weekly_budget(self):
        report = build_demo_report(self.request)
        self.assertTrue(all(task.hours <= self.request.weekly_hours for task in report.sprint))

    def test_same_profile_has_stable_scores(self):
        first = build_demo_report(self.request)
        second = build_demo_report(self.request)
        self.assertEqual(first.readiness_score, second.readiness_score)
        self.assertEqual(first.gaps, second.gaps)

    def test_personal_identifiers_do_not_reappear(self):
        request = self.request.model_copy(
            update={"resume_text": "Aarav Mehta\naarav@example.com +91 98765 43210 Python SQL"}
        )
        report_json = build_demo_report(request).model_dump_json()
        self.assertNotIn("aarav@example.com", report_json)
        self.assertNotIn("98765", report_json)


if __name__ == "__main__":
    unittest.main()

