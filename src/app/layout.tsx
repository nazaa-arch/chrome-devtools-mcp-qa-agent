import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Chrome DevTools MCP QA Regression Agent",
  description: "Automated E2E console, network, and visual layout regression dashboard.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body style={{ fontFamily: "system-ui, sans-serif", margin: 0, background: "#0f172a", color: "#e2e8f0" }}>
        {children}
      </body>
    </html>
  );
}
