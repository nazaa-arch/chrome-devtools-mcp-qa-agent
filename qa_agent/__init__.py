"""Chrome DevTools MCP E2E Visual Regression Analyzer (stdlib-only)."""

from .analyzer import (
    BoundingBox,
    RegressionFinding,
    RegressionReport,
    analyze_devtools_trace,
    render_pr_markdown,
)

__all__ = [
    "BoundingBox",
    "RegressionFinding",
    "RegressionReport",
    "analyze_devtools_trace",
    "render_pr_markdown",
]
