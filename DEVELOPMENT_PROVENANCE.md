# Development Provenance — Civic AI Readiness Lab

**Date:** December 16, 2026
**Project:** Team Golden — NEXUS-006 Open-Weight Rebuild

## Purpose

This document records the development history, model
attribution, verification practices, and limitations of
the Civic AI Readiness Lab rebuild.

## Original Development History

An earlier Civic AI Readiness Lab implementation was
developed with both open-weight and closed-weight
model assistance.

That history is retained separately.

The original public repository is:

https://github.com/techgeek57/civic-ai-readiness-lab

The NEXUS-006 rebuild was performed in a separate
workspace and did not overwrite the original source
or its development checkpoints.

## Open-Weight Rebuild

Workspace:

NEXUS-006-open-only/civic-ai-rebuild

The rebuild used Fireworks Nexus Auto configured
to restrict model routing to the Fireworks provider.

Development-session model usage was independently
inspected using Nexus CLI session attribution reports.

## Models Observed

| Model | Development role |
|---|---|
| DeepSeek V4.1 Flash Ultra-fast | Decision engine, HTTP server, browser interface and corrections |
| GLM-5.3 | Unit tests, HTTP tests, browser interface development |

The audited NEXUS-006 sessions reported no
closed-weight model requests.

This statement applies to the audited rebuild
sessions, not to the original project.

## Engineering Process

The implementation followed a staged process:

1. Implement deterministic screening rules.
2. Independently validate the decision engine.
3. Create and test the HTTP API.
4. Build an accessible browser interface.
5. Integrate browser and API using one origin.
6. Validate three synthetic screening scenarios.
7. Correct stale-result presentation.
8. Preserve verified checkpoints using SHA-256.

## Independent Verification

The application was tested using Python unittest
and a real localhost browser session.

Verified results include:

- 28 decision-engine tests passed
- 18 HTTP and security tests passed
- 46 permanent regression tests passed
- Three screening outcomes demonstrated in browser
- Keyboard navigation exercised successfully
- Start New Screening behavior demonstrated
- Manual editing verified to clear old results
- SHA-256 checkpoints preserved

This testing is not a production security or
accessibility certification.

## Runtime Architecture

The application does not call an LLM to classify
screening requests.

The readiness classifications are determined by
transparent Python rules in readiness.py.

The open-weight models assisted in development,
testing, interface implementation, and debugging.

## Known Limitations

The application is an educational localhost
proof of concept.

It does not provide:

- Production authorization
- Legal or regulatory compliance certification
- Authentication or access-control enforcement
- External hosting or TLS
- Comprehensive security assurance
- Formal accessibility certification

No county data, credentials, or restricted records
were used as application inputs.

## Competition Integrity

The NEXUS-006 rebuild is documented independently
from the original mixed-model implementation.

The rebuild does not erase the original history.

Eligibility for the Open-Weight Only category is
subject to the competition organizers' interpretation
and applicable rules.

Any submission should disclose this distinction
accurately and avoid presenting the original project
as exclusively open-weight-developed.

## Guiding Principle

Vision first, structure second, results always.

Less slop, more science.
