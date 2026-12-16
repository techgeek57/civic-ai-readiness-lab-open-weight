# Civic AI Readiness Lab

**An educational public-sector AI use-case screening tool.**

Civic AI Readiness Lab helps public agencies explore early
AI governance questions through a transparent, deterministic
screening workflow.

The application was developed using Fireworks Nexus and
Fireworks-served open-weight models.

## Purpose

Public-sector employees often need a structured starting
point for evaluating proposed AI use cases.

This educational prototype asks five questions about:

- The proposed use case
- Sensitive information
- Adverse decisions
- Meaningful human review
- Source verification

It generates one of three educational classifications:

| Classification | Meaning |
|---|---|
| READY_FOR_PILOT | Initial screening conditions are satisfied |
| REVIEW_REQUIRED | Additional safeguards or review are required |
| NOT_READY | One or more blocking conditions are present |

**A screening result does not authorize deployment.**

## Architecture

The application includes:

- `readiness.py` — deterministic decision engine
- `server.py` — localhost HTTP server and JSON API
- `index.html` — responsive browser interface
- `test_readiness.py` — decision-engine unit tests
- `test_server.py` — HTTP and security tests

The screening decisions are made by deterministic Python
rules, not by an LLM at runtime.

AI models assisted with software development.

## Requirements

- Python 3.12 or compatible version
- Modern web browser
- No external Python packages
- No external services required at runtime

## Running Locally

From the project directory:

```bash
python3 -B server.py
```

Open:

http://127.0.0.1:8765/

The application binds to the local loopback interface.

Press Ctrl+C to stop the server.

## Running Tests

```bash
python3 -B -m unittest test_readiness test_server
```

The independently verified baseline contains:

- 28 decision-engine tests
- 18 HTTP and security tests
- 46 passing tests total

All three screening classifications have also been
demonstrated in a real browser.

## Educational Examples

The interface includes three fictional use cases:

1. Public Information Assistant — READY_FOR_PILOT
2. Sensitive Employee Records — REVIEW_REQUIRED
3. Automated Benefits Denial — NOT_READY

All examples use synthetic data.

## Privacy and Security

- No real government records are required
- No external API calls are made at runtime
- No authentication credentials are required
- The server binds to 127.0.0.1
- JSON requests are limited to 16 KiB
- The application does not implement general file serving
- Screening responses use deterministic rules

## Known Limitations

This is not a production-ready government system.

The prototype does not provide:

- Legal or regulatory compliance certification
- Privacy or cybersecurity authorization
- Authentication or role-based access controls
- TLS or externally accessible hosting
- Explicit connection-read timeouts or concurrency limits
- A comprehensive accessibility certification

Do not submit real personal, confidential, restricted,
or otherwise sensitive information.

## Development and Provenance

This repository represents a separately documented rebuild
developed through Fireworks Nexus sessions using
Fireworks-served open-weight models, including DeepSeek
V4.1 Flash and GLM-5.3.

The development process included:

- Model attribution audits
- Independent regression tests
- SHA-256 checkpoints
- Source-code reviews
- Browser acceptance testing
- Recovery from interrupted generation sessions

An earlier version of this application was developed
separately with mixed open- and closed-model assistance.
That history has been retained rather than concealed.

This independent rebuild does not itself determine
eligibility for any particular competition category.

## Project Status

Educational proof of concept.

**Technology with a human purpose.**
