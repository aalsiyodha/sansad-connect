# Agent instructions

Read README.md, docs/roadmap.md and docs/data-policy.md before changes. Preserve independent non-partisan civic purpose, static browser-first architecture, source attribution, pinned verified Sansad Data snapshots, and existing contact uncertainty disclosures. No automated messaging, account system or paid backend without explicit approval. Run python -m unittest discover -s tests locally for relevant changes.

## Working procedure
- Read relevant decision records and live open PRs; use current repository evidence rather than stale conversation assumptions.
- Minimalism by default; preserve existing behavior, accessibility, compatibility and data integrity. Avoid unnecessary dependencies, refactors and generic AI-generated UI or copy. Keep related changes in one authorized branch/PR, separate commits where useful.
- Never expose secrets or private data. Record actual tests, changes, unresolved blockers and next steps. Do not claim deployment or validation without evidence. No unapproved production release.

## Mandatory owner-wide zero-expenditure development policy (2026-12-12)
- Default budget is zero for all private repositories and connected infrastructure. Never enable paid usage, increase budgets, add payment methods, buy services or switch repository visibility to obtain free compute without explicit owner approval. Free-tier limits apply across projects; do not evade them through alternate accounts.
- Before starting work, estimate shared Actions minutes, storage, bandwidth, API and hosting consumption; inspect available usage information. If unavailable, state uncertainty and minimize compute. Stop automatic retries when billing, quota or runner provisioning blocks execution.
- Batch logically related edits on a reserved branch; avoid one build per small commit. Prefer local/offline targeted tests and a single fresh consolidated integration run; documentation-only edits must not trigger full application CI or deployment unless executable contracts are affected.
- Design workflows with relevant path filters, cancellation of superseded non-production runs, dependency caching where cost-effective, short justified artifact retention, and minimal schedules/event-driven triggers. Avoid redundant CI and deployment builds where verified exact-revision artifacts can safely be reused. Do not cancel in-progress critical production migrations or weaken release/security gates.
- Retain independent integration review, exact-head validation, production smoke tests, access controls and data integrity. No bypass of failed/missing mandatory checks. When free hosted CI is unavailable, use authorized trusted local validation or a reviewed securely isolated runner, then follow the approved deployment process; if required checks cannot run, hold merge/release rather than silently weakening them.
- Record consumption, actual tests, pending blockers and any owner-approved exceptions. This rule applies to every future private project, not merely this repository. Workflow changes are a separate reviewed task; documentation of this policy does not imply automation is already optimized.
