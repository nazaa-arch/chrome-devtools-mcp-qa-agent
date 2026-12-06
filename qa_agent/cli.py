"""CLI for analyzing Chrome DevTools MCP traces and generating GitHub PR fix reports."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List, Optional

from .analyzer import analyze_devtools_trace, render_pr_markdown


SAMPLE_TRACE = {
    "url": "http://localhost:3000/checkout",
    "cls_score": 0.18,
    "console_messages": [
        {"level": "error", "text": "Hydration failed because the initial UI does not match server HTML"}
    ],
    "network_requests": [
        {"method": "POST", "url": "/api/checkout/coupon", "status": 500},
        {"method": "GET", "url": "/api/cart", "status": 200},
    ],
    "layout_diffs": [
        {
            "selector": ".checkout-cta",
            "before": {"x": 120, "y": 420, "width": 240, "height": 48},
            "after": {"x": 120, "y": 462, "width": 240, "height": 48},
        }
    ],
}


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Chrome DevTools MCP QA Regression Agent CLI")
    parser.add_argument("--trace", type=str, help="Path to Chrome DevTools MCP trace JSON")
    parser.add_argument("--format", choices=("json", "markdown"), default="markdown")
    args = parser.parse_args(argv)

    trace = json.loads(Path(args.trace).read_text(encoding="utf-8")) if args.trace else SAMPLE_TRACE
    report = analyze_devtools_trace(trace)
    if args.format == "json":
        print(json.dumps(report.to_dict(), indent=2))
    else:
        print(render_pr_markdown(report))
    return 0 if report.status == "pass" else 1


if __name__ == "__main__":
    sys.exit(main())
