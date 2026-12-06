import { NextResponse } from "next/server";
import { getSampleRegressionReport } from "@/lib/regression";

export async function GET() {
  return NextResponse.json(getSampleRegressionReport(), { status: 200 });
}

export async function POST(request: Request) {
  const body = (await request.json()) as {
    url?: string;
    cls_score?: number;
    console_errors?: number;
    failed_requests?: number;
  };
  const cls = Number(body.cls_score ?? 0);
  const consoleErrors = Number(body.console_errors ?? 0);
  const failedReqs = Number(body.failed_requests ?? 0);
  const status = consoleErrors > 0 || failedReqs > 0 || cls > 0.25 ? "fail" : cls > 0.1 ? "warn" : "pass";

  return NextResponse.json({
    url: body.url ?? "http://localhost:3000",
    status,
    cls_score: cls,
    pr_action: status === "pass" ? "approve_visual_check" : "open_regression_fix_comment",
  });
}
