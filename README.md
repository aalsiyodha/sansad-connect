# SansadConnect

**Your voice. Your Parliament.**

A lightweight, independent and non-partisan civic tool for India.

[**Open SansadConnect →**](https://aalsiyodha.github.io/sansad-connect/) · [Report a problem](https://github.com/aalsiyodha/sansad-connect/issues) · [Sansad Data](https://github.com/aalsiyodha/sansad-data)

## What you can do

- Find Lok Sabha and Rajya Sabha representatives by name, constituency, state or party.
- Open official contact sources and prepare a letter in your own email app.
- Explore official parliamentary records before writing.
- Use PIN-based constituency discovery when a validated boundary dataset becomes available.

No account, advertising, automated messaging or paid backend.

## Data and trust

The directory is synchronised weekly from a pinned Sansad Data revision, checking checksums and coverage. Contact information is a separate, source-attributed collection; a missing address means it has not been retrieved or matched, not that no email exists. PIN results are approximate and may include multiple constituencies. Confirm current membership, contact details and electoral constituency with official sources.

## Repository

```text
index.html          Representative directory
draft.html          Letter preparation
assets/
  css/              Website styles
  js/               Browser logic
data/               Validated static snapshots
collectors/         Data synchronisation
tests/              Regression tests
docs/               Roadmap and source policy
.github/workflows/  Weekly automation
```

Run locally: `python -m http.server` then open localhost:8000. Tests: `python -m unittest discover -s tests`.

Independent, not affiliated with Parliament. See [roadmap](docs/roadmap.md) and [data policy](docs/data-policy.md).
