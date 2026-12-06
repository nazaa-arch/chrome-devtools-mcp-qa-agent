"""Ingests Chrome DevTools MCP trace logs to detect console, network, and visual layout regressions."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass(frozen=True)
class BoundingBox:
    x: float
    y: float
    width: float
    height: float

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "BoundingBox":
        return cls(
            x=float(data.get("x", 0.0)),
            y=float(data.get("y", 0.0)),
            width=float(data.get("width", 0.0)),
            height=float(data.get("height", 0.0)),
        )


@dataclass
class RegressionFinding:
    category: str  # "console_error" | "network_failure" | "layout_shift" | "cls_threshold"
    severity: str  # "low" | "medium" | "high" | "critical"
    title: str
    detail: str
    suggested_fix: str
    selector: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "category": self.category,
            "severity": self.severity,
            "title": self.title,
            "detail": self.detail,
            "suggested_fix": self.suggested_fix,
            "selector": self.selector,
        }


@dataclass
class RegressionReport:
    url: str
    status: str  # "pass" | "warn" | "fail"
    cls_score: float
    findings: List[RegressionFinding] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "url": self.url,
            "status": self.status,
            "cls_score": round(self.cls_score, 4),
            "finding_count": len(self.findings),
            "findings": [f.to_dict() for f in self.findings],
        }


def analyze_devtools_trace(
    trace: Dict[str, Any],
    layout_shift_px_threshold: float = 8.0,
    cls_fail_threshold: float = 0.1,
) -> RegressionReport:
    """Analyze a Chrome DevTools MCP trace payload for E2E & visual regressions."""
    url = str(trace.get("url", "http://localhost:3000"))
    cls_score = float(trace.get("cls_score", 0.0))
    findings: List[RegressionFinding] = []

    # 1. Console errors
    for msg in trace.get("console_messages", []):
        level = str(msg.get("level", "")).lower()
        text = str(msg.get("text", ""))
        if level in ("error", "exception"):
            is_hydration = "hydration" in text.lower() or "typeerror" in text.lower()
            findings.append(
                RegressionFinding(
                    category="console_error",
                    severity="critical" if is_hydration else "high",
                    title="Runtime Console Error",
                    detail=text,
                    suggested_fix=(
                        "Inspect SSR/client state mismatch or null guards in component render path."
                        if is_hydration
                        else "Handle uncaught runtime error and add regression unit test."
                    ),
                )
            )

    # 2. Failed HTTP 4xx/5xx network requests
    for req in trace.get("network_requests", []):
        status = int(req.get("status", 200))
        req_url = str(req.get("url", ""))
        method = str(req.get("method", "GET"))
        if status >= 500:
            findings.append(
                RegressionFinding(
                    category="network_failure",
                    severity="critical",
                    title=f"HTTP {status} Server Error ({method})",
                    detail=f"Request to {req_url} returned status {status}.",
                    suggested_fix="Check backend route handler logs and add error boundary fallback.",
                )
            )
        elif status >= 400:
            findings.append(
                RegressionFinding(
                    category="network_failure",
                    severity="high" if status in (401, 403, 404) else "medium",
                    title=f"HTTP {status} Client Error ({method})",
                    detail=f"Request to {req_url} returned status {status}.",
                    suggested_fix="Verify endpoint path, auth headers, or request schema.",
                )
            )

    # 3. CLS threshold
    if cls_score > cls_fail_threshold:
        findings.append(
            RegressionFinding(
                category="cls_threshold",
                severity="high" if cls_score >= 0.25 else "medium",
                title=f"Cumulative Layout Shift ({cls_score:.3f} > {cls_fail_threshold})",
                detail=f"Measured CLS {cls_score:.3f} exceeds Core Web Vitals budget ({cls_fail_threshold}).",
                suggested_fix="Reserve explicit width/height or aspect-ratio on async images and banners.",
            )
        )

    # 4. Layout bounding-box diffs
    for diff in trace.get("layout_diffs", []):
        selector = str(diff.get("selector", "unknown"))
        before = BoundingBox.from_dict(diff.get("before", {}))
        after = BoundingBox.from_dict(diff.get("after", {}))
        delta_x = abs(after.x - before.x)
        delta_y = abs(after.y - before.y)
        delta_w = abs(after.width - before.width)
        delta_h = abs(after.height - before.height)
        max_delta = max(delta_x, delta_y, delta_w, delta_h)
        if max_delta >= layout_shift_px_threshold:
            findings.append(
                RegressionFinding(
                    category="layout_shift",
                    severity="high" if max_delta >= 24.0 else "medium",
                    title=f"Visual Layout Shift on `{selector}` ({max_delta:.1f}px)",
                    detail=(
                        f"Bounding box delta: dx={delta_x:.1f}px, dy={delta_y:.1f}px, "
                        f"dw={delta_w:.1f}px, dh={delta_h:.1f}px."
                    ),
                    suggested_fix=f"Stabilize CSS layout constraints (min-height/grid track) for `{selector}`.",
                    selector=selector,
                )
            )

    if any(f.severity in ("critical", "high") for f in findings):
        status = "fail"
    elif findings:
        status = "warn"
    else:
        status = "pass"

    return RegressionReport(url=url, status=status, cls_score=cls_score, findings=findings)


def render_pr_markdown(report: RegressionReport) -> str:
    """Draft a structured GitHub PR fix report in Markdown."""
    lines = [
        f"## Chrome DevTools MCP QA Regression Report (`{report.status.upper()}`)",
        f"- **Target URL**: `{report.url}`",
        f"- **CLS Score**: `{report.cls_score:.3f}`",
        f"- **Findings**: `{len(report.findings)}`",
        "",
    ]
    if not report.findings:
        lines.append("No console, network, or layout regressions detected.")
        return "\n".join(lines)

    lines.append("### Detected Regressions & Suggested Fixes")
    for idx, f in enumerate(report.findings, start=1):
        lines.append(f"{idx}. **[{f.severity.upper()}] {f.title}** (`{f.category}`)")
        lines.append(f"   - Detail: {f.detail}")
        lines.append(f"   - Suggested Fix: {f.suggested_fix}")
    return "\n".join(lines)
