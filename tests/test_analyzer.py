import unittest

from qa_agent import analyze_devtools_trace, render_pr_markdown
from qa_agent.cli import SAMPLE_TRACE


class TestDevToolsQAAgent(unittest.TestCase):
    def test_clean_trace_passes(self) -> None:
        trace = {
            "url": "http://localhost:3000",
            "cls_score": 0.02,
            "console_messages": [{"level": "info", "text": "App mounted"}],
            "network_requests": [{"method": "GET", "url": "/api/health", "status": 200}],
            "layout_diffs": [
                {
                    "selector": ".hero",
                    "before": {"x": 0, "y": 0, "width": 1200, "height": 400},
                    "after": {"x": 0, "y": 2, "width": 1200, "height": 400},
                }
            ],
        }
        report = analyze_devtools_trace(trace)
        self.assertEqual(report.status, "pass")
        self.assertEqual(len(report.findings), 0)

    def test_console_hydration_error_is_critical(self) -> None:
        report = analyze_devtools_trace({
            "url": "http://localhost:3000/dashboard",
            "console_messages": [{"level": "error", "text": "Hydration mismatch on client"}],
        })
        self.assertEqual(report.status, "fail")
        self.assertEqual(report.findings[0].severity, "critical")
        self.assertEqual(report.findings[0].category, "console_error")

    def test_network_4xx_and_5xx_classification(self) -> None:
        report = analyze_devtools_trace({
            "url": "http://localhost:3000/orders",
            "network_requests": [
                {"method": "GET", "url": "/api/orders", "status": 404},
                {"method": "POST", "url": "/api/pay", "status": 502},
            ],
        })
        self.assertEqual(report.status, "fail")
        severities = [f.severity for f in report.findings]
        self.assertIn("high", severities)
        self.assertIn("critical", severities)

    def test_layout_shift_and_cls_detection(self) -> None:
        report = analyze_devtools_trace({
            "url": "http://localhost:3000/pricing",
            "cls_score": 0.19,
            "layout_diffs": [
                {
                    "selector": "#buy-btn",
                    "before": {"x": 100, "y": 300, "width": 200, "height": 44},
                    "after": {"x": 100, "y": 335, "width": 200, "height": 44},
                }
            ],
        })
        categories = {f.category for f in report.findings}
        self.assertIn("cls_threshold", categories)
        self.assertIn("layout_shift", categories)

    def test_pr_markdown_contains_fixes(self) -> None:
        report = analyze_devtools_trace(SAMPLE_TRACE)
        md = render_pr_markdown(report)
        self.assertIn("Chrome DevTools MCP QA Regression Report (`FAIL`)", md)
        self.assertIn("Suggested Fix:", md)
        self.assertIn(".checkout-cta", md)


if __name__ == "__main__":
    unittest.main()
