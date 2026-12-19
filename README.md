# Chrome DevTools MCP E2E Visual Regression Agent

[![CI](https://github.com/nazaa-arch/chrome-devtools-mcp-qa-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/nazaa-arch/chrome-devtools-mcp-qa-agent/actions/workflows/ci.yml) ![Update](https://img.shields.io/badge/label-update%20%7C%202026--12--19-2ea44f) ![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)

Agen QA E2E & regresi visual otomatis berbasis **Python (stdlib-only)** dan **TypeScript / Next.js 15** yang menganalisis trace **Chrome DevTools MCP** (console error, HTTP 4xx/5xx, skor CLS, dan pergeseran *bounding-box* layout) untuk menghasilkan laporan perbaikan Pull Request GitHub secara otomatis.

## Fitur Utama / Key Features

- **Console & Hydration Error Detection**: Mendeteksi error runtime dan hydration mismatch secara otomatis.
- **Network Failure Classifier**: Mengklasifikasikan kegagalan HTTP 4xx dan 5xx beserta saran perbaikan.
- **Visual Layout Bounding-Box Diff & CLS Budget**: Mendeteksi pergeseran koordinat elemen (`dx`, `dy`, `dw`, `dh`) dan pelanggaran Core Web Vitals CLS.
- **GitHub PR Fix Report Generator**: Menghasilkan ringkasan Markdown terstruktur siap tempel di komentar PR.
- **Next.js QA Regression Dashboard & API**: Antarmuka visual di `src/app/page.tsx` dan endpoint `src/app/api/regressions/route.ts`.

## Penggunaan / Usage

### CLI
```bash
python -m qa_agent.cli --format markdown
```

### Unit Tests
```bash
python -m unittest discover -s tests -v
```

### Next.js Dashboard (Opsional)
```bash
npm install
npm run dev
```

## Lisensi
MIT License — Copyright (c) 2026 Muhammad Naza Firmansyah
