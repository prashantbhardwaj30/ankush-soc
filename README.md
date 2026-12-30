# ANKUSH-SOC

![status: design specification — not implemented](https://img.shields.io/static/v1?label=status&message=design%20specification%20%E2%80%94%20not%20implemented&color=orange) [![CI](https://github.com/prashantbhardwaj30/ankush-soc/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/prashantbhardwaj30/ankush-soc/actions/workflows/ci.yml)

**Status: design specification — not implemented.**

Author: Prashant Bhardwaj

**Status: Design and pitch specification — not implemented; no measured production results.**

ANKUSH-SOC is a deterministic-first, read-only triage and regulatory-clock layer designed to sit beside an Indian bank's Cyber SOC and bridge the operational gap between **Cyber SOC** (IAM, portal role and OTP tampering, SIEM) and **Payments Ops / FRM** (maker-checker and beneficiary velocity) inside the six-hour RBI DAKSH reporting clock. It does not replace the bank's SIEM or FRM engine.

## Architecture: 4 deterministic engines + 2 bounded LLM roles

All ingestion, correlation, scoring, internal IOC lookup, and audit logging run deterministically in code/rules. Generative AI is restricted to two bounded, read-only roles (Analyst Brief & Explainer, and Compliance Clock & Pack Drafter) wired strictly after deterministic evaluation, with untrusted-field isolation, a no-downgrade invariant, and a `[LLM-BYPASSED]` deterministic failover path.

## Phase 0 (Shadow PoV) vs. Phase 1 (Bank-Hosted Production)

| Dimension | Phase 0 — 90-Day M365 Shadow PoV (incl. 60-day pilot) | Phase 1 — Bank-Hosted Production |
| --- | --- | --- |
| Purpose & status | Read-only proof of value on masked extracts; **explicitly not production** | Live bank-funded, bank-operated production deployment inside Indian jurisdiction |
| Hosting & ingestion | M365 maker stack (Copilot Studio, Power Automate, CSV/SharePoint extracts); zero Azure spend, zero admin rights | Bank-hosted India SIEM/SOAR + streaming bus (Kafka / Event Hubs / syslog) + per-corporate UEBA |
| Tokenization & routing | Masked read-only extracts; Teams adaptive cards to SOC L2 | Bank-controlled reversible tokenization vault; ITSM/SOAR tickets (ServiceNow / Jira / Sentinel / XSOAR) |
| Audit ledger | SharePoint list or Dataverse table (PoV-only; **not** forensic WORM) | WORM / cryptographically hash-chained India store (180-day CERT-In retention; 1-year+ DPDP Rule 6 ready) |
| LLM inference | Copilot Studio post-rules (cross-region generative AI OFF unless bank admin confirms in-region) | Bank-hosted India-only LLM (on-prem or India private VPC) with VAPT & prompt-injection CI red-teaming |
| FPR gate & resilience | Pre-registered shadow replay target: `<= 20%` FPR | Production gate: high-severity FPR `< 2–5%`; HA/DR **RTO <= 15 min**, **RPO <= 1 min**, `[LLM-BYPASSED]` fallback |
| Action authority | Read-only; zero write connectors | Dual-control approval gates; RBI (DAKSH) and CERT-In filings remain human-only |

## Repository contents

- [docs/ankush-soc-spec.md](docs/ankush-soc-spec.md) — Complete six-section architecture, Indian BFSI attack landscape, 60-day shadow pilot specification, RBI/CERT-In/DPDP compliance mapping, 90-day Phase 0 / Phase 1 build roadmap, and one-page CISO pitch.
- [skills/corporate-payment-anomaly-triage/SKILL.md](skills/corporate-payment-anomaly-triage/SKILL.md) — Standalone specification for the first bounded read-only triage skill (maker-checker, role-change, OTP-bypass, and new-beneficiary bursts).
- [examples/synthetic-triage-case.md](examples/synthetic-triage-case.md) — SYNTHETIC worked example: input, deterministic decision, expected brief, escalation, and six-hour clock.

## Notices

- **Trademark notice:** Trademark clearance for "ANKUSH-SOC" has not been performed.
- **Disclaimer:** Technical design specification only; not legal or regulatory compliance advice. Regulatory clauses cited reflect public texts as of December 2026 and must be verified by the bank's own legal and compliance teams.

## License

Licensed under the [Apache License, Version 2.0](LICENSE). Copyright 2026 Prashant Bhardwaj.
