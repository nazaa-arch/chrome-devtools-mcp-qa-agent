export type RegressionCategory =
  | "console_error"
  | "network_failure"
  | "layout_shift"
  | "cls_threshold";

export type Severity = "low" | "medium" | "high" | "critical";

export interface RegressionFinding {
  category: RegressionCategory;
  severity: Severity;
  title: string;
  detail: string;
  suggested_fix: string;
  selector?: string | null;
}

export interface RegressionReport {
  url: string;
  status: "pass" | "warn" | "fail";
  cls_score: number;
  finding_count: number;
  findings: RegressionFinding[];
}

export function getSampleRegressionReport(): RegressionReport {
  const findings: RegressionFinding[] = [
    {
      category: "console_error",
      severity: "critical",
      title: "Runtime Console Error",
      detail: "Hydration failed because the initial UI does not match server HTML.",
      suggested_fix: "Inspect SSR/client state mismatch or null guards in component render path.",
    },
    {
      category: "network_failure",
      severity: "critical",
      title: "HTTP 500 Server Error (POST)",
      detail: "Request to /api/checkout/coupon returned status 500.",
      suggested_fix: "Check backend route handler logs and add error boundary fallback.",
    },
    {
      category: "layout_shift",
      severity: "high",
      title: "Visual Layout Shift on `.checkout-cta` (42.0px)",
      detail: "Bounding box delta: dx=0.0px, dy=42.0px, dw=0.0px, dh=0.0px.",
      suggested_fix: "Stabilize CSS layout constraints (min-height/grid track) for `.checkout-cta`.",
      selector: ".checkout-cta",
    },
  ];

  return {
    url: "http://localhost:3000/checkout",
    status: "fail",
    cls_score: 0.18,
    finding_count: findings.length,
    findings,
  };
}
