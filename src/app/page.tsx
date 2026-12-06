import { getSampleRegressionReport } from "@/lib/regression";

export default function HomePage() {
  const report = getSampleRegressionReport();

  return (
    <main style={{ maxWidth: 960, margin: "0 auto", padding: "2rem" }}>
      <h1 style={{ marginBottom: "0.25rem" }}>Chrome DevTools MCP QA Regression Dashboard</h1>
      <p style={{ color: "#94a3b8", marginTop: 0 }}>
        Target: <code>{report.url}</code> | Status: <strong>{report.status.toUpperCase()}</strong> | CLS: {report.cls_score}
      </p>

      <section style={{ display: "grid", gap: "1rem", marginTop: "1.5rem" }}>
        {report.findings.map((finding, idx) => (
          <article
            key={idx}
            style={{ background: "#1e293b", padding: "1rem", borderRadius: 8, border: "1px solid #334155" }}
          >
            <div style={{ fontSize: 12, color: "#f87171", textTransform: "uppercase", fontWeight: 700 }}>
              {finding.severity} · {finding.category}
            </div>
            <h2 style={{ margin: "0.25rem 0 0.5rem" }}>{finding.title}</h2>
            <p style={{ margin: "0 0 0.5rem", color: "#cbd5e1" }}>{finding.detail}</p>
            <p style={{ margin: 0, color: "#38bdf8", fontSize: 14 }}>
              <strong>Suggested Fix:</strong> {finding.suggested_fix}
            </p>
          </article>
        ))}
      </section>
    </main>
  );
}
