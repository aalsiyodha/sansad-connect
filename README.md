# SansadConnect

Independent, non-partisan directory and civic correspondence tool for India.

Find parliamentary representatives by name, state, constituency or party. Confirm current membership and contact details using official links. Prepare a letter and send it yourself; the app does not send messages.

## Data
[Sansad Data](https://github.com/aalsiyodha/sansad-data) is the upstream data infrastructure. Weekly sync resolves a single commit, validates catalogue counts and SHA-256, checks privacy and coverage, then publishes the local static snapshot. Failed sync preserves the last published version. No backend, API key or per-visitor upstream request.

Source import date is not independent verification. Question-to-MP attribution and PIN lookup are not yet supported.

Run locally with python -m http.server. Tests: python -m unittest discover -s tests. Sync: python collectors/sync.py.
