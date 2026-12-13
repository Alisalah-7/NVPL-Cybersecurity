# NVPL Cybersecurity Project

**Web Application Security Assessment, Remediation and Retesting**

NVPL is a controlled cybersecurity laboratory project that demonstrates how common authentication and credential-handling weaknesses can be identified, assessed, remediated and retested in a Python Flask application. The project compares an intentionally vulnerable baseline with a security-hardened educational implementation using SQLite.

> **Educational use only:** Both versions are intended for an isolated, authorized laboratory with synthetic accounts. Do not deploy the vulnerable application publicly or use the project to test systems without permission. The remediated version is a laboratory implementation, not a production-ready authentication service.

## Table of contents

- [Project objectives](#project-objectives)
- [Technology stack](#technology-stack)
- [Architecture](#architecture)
- [Repository structure](#repository-structure)
- [Assessment methodology](#assessment-methodology)
- [Vulnerability register](#vulnerability-register)
- [Security remediation](#security-remediation)
- [Retesting results](#retesting-results)
- [Screenshots and evidence](#screenshots-and-evidence)
- [Local setup](#local-setup)
- [Limitations and future improvements](#limitations-and-future-improvements)
- [Security assessment report](#security-assessment-report)
- [References](#references)

## Project objectives

- Build a reproducible web application security laboratory.
- Identify and document four authentication-related security weaknesses.
- Assess findings using a project-specific risk matrix, CVSS v3.1 and CWE identifiers.
- Map findings to OWASP Top 10:2025 categories.
- Implement defensive controls in a separate application version.
- Validate remediation and preserve normal application functionality through regression testing.

## Technology stack

| Technology | Purpose |
| --- | --- |
| Python | Backend implementation and controlled testing |
| Flask | Web application framework |
| SQLite | Local relational database |
| Werkzeug Security | Salted scrypt password hashing and verification |
| Flask-Limiter | Authentication request throttling |
| HTML and CSS | Login and dashboard interfaces |
| Burp Suite | HTTP request and response inspection |
| DB Browser for SQLite | Local credential-storage inspection |
| Python unittest.mock | Controlled database exception testing |
| Kali Linux | Laboratory environment |
| Git and GitHub | Version control and project documentation |

## Architecture

```mermaid
flowchart TD
    B[Browser / Local test client] --> V[Baseline Flask application<br/>Port 5000]
    B --> S[Remediated Flask application<br/>Port 5001]
    V --> VD[(Baseline SQLite database)]
    S --> SD[(Remediated SQLite database)]
    S --> L[Authentication and exception logs]
```

The two implementations share the same visual design but use separate backend code and databases. The baseline is preserved for comparison. The remediated version introduces parameterized queries, secure password hashing, authentication throttling and generic error responses.

## Repository structure

```text
NVPL-Cybersecurity/
├── vulnerable/
│   ├── app.py
│   ├── static/
│   │   └── style.css
│   └── templates/
│       ├── login.html
│       └── dashboard.html
├── secure/
│   ├── app.py
│   ├── static/
│   │   └── style.css
│   └── templates/
│       ├── login.html
│       └── dashboard.html
├── evidence/
│   ├── sqli/
│   ├── plaintext-passwords/
│   ├── brute-force/
│   ├── error-messages/
│   ├── remediation/
│   └── retesting/
│       ├── sqli/
│       ├── plaintext-passwords/
│       ├── brute-force/
│       ├── error-messages/
│       └── functional/
├── report/
│   └── NVPL-Security-Assessment-Report.pdf
├── .gitignore
├── requirements.txt
└── README.md
```

This tree shows the intended repository contents after evidence is organized. Runtime databases, virtual environments, Python caches and secrets are excluded from version control. The PDF security report is located in the `report/` directory.

## Assessment methodology

The assessment combined black-box testing, source-code review, database inspection and controlled regression tests. All tests were performed within the authorized laboratory scope using synthetic accounts.

1. Establish and verify baseline functionality.
2. Collect evidence of the identified weaknesses.
3. Analyze root causes and confirmed versus potential impacts.
4. Assess risk and assign CVSS v3.1 Base Scores.
5. Classify findings using CWE and OWASP Top 10:2025.
6. Implement remediation in the separate `secure/` implementation.
7. Retest security controls and verify normal application behavior.

### Risk assessment model

Project risk is calculated as **Likelihood × Impact**, with each factor rated from 1 to 5. The resulting categories are Low (1–4), Medium (5–9), High (10–16) and Critical (17–25).

Project risk is a prioritization judgment for this educational scenario. CVSS Base Scores are separate technical severity estimates and are not intended to represent the actual business risk of an isolated laboratory.

## Vulnerability register

| ID | Finding | CWE | OWASP Top 10:2025 | Project risk | Risk score | CVSS v3.1 |
| --- | --- | --- | --- | --- | ---: | ---: |
| NVPL-01 | SQL Injection | CWE-89 | A05 – Injection | Critical | 25/25 | 6.5 |
| NVPL-02 | Plaintext Password Storage | CWE-256 | A04 – Cryptographic Failures | High | 12/25 | 5.5 |
| NVPL-03 | Lack of Rate Limiting | CWE-307 | A07 – Authentication Failures | Medium | 9/25 | 4.8 |
| NVPL-04 | Verbose Error Messages | CWE-209 | A10 – Mishandling of Exceptional Conditions | Low | 4/25 | 5.3 |

All four selected weaknesses were documented in the baseline. The CVSS scores correspond to the assessment assumptions and all fall within the Medium CVSS severity range. HTTP-based scores assume a network-reachable deployment; the credential-storage score assumes sufficient local read access. The rate-limiting score assumes potential account compromise under additional conditions. The A04 classification is a thematic mapping to inadequate password protection; hardcoded credentials also relate to A07 and CWE-259.

### Finding summaries

| Finding | Observed evidence | Potential security impact |
| --- | --- | --- |
| NVPL-01 | Unauthorized authentication and access to the administrator dashboard in the baseline | Compromise of authentication and protected information |
| NVPL-02 | Three baseline accounts had readable plaintext passwords in the database; initial credentials also appeared in source code | Credential exposure if database or source access is obtained |
| NVPL-03 | 36 invalid requests returned HTTP 401 without observable throttling | Increased exposure to credential-based attacks |
| NVPL-04 | Internal database syntax error details appeared in HTTP responses and the user interface | Unnecessary disclosure of backend implementation details |

Database extraction or modification through SQL injection, successful password guessing and service disruption were not demonstrated. The baseline rate-limiting test used a nonexistent account; account-specific lockout was not independently assessed.

## Security remediation

| Security control | Baseline | Remediated implementation |
| --- | --- | --- |
| SQL query handling | Direct input interpolation | Parameterized SQLite queries |
| Password storage | Plaintext credentials | Salted scrypt password hashes |
| Password verification | Direct comparison | Werkzeug hash verification |
| Authentication throttling | No observed limits | Five POST login requests per minute per IP |
| Exception handling | Internal database errors exposed | Generic client responses and server-side exception logging |
| Session configuration | Baseline session configuration | Environment-provided secret key, separate cookie name, HttpOnly and SameSite=Lax |
| Database storage | Baseline database | Separate remediated database with restrictive file permissions configured |

Additional measures include interactive account creation without hardcoded passwords in the remediated implementation, dummy hash verification for nonexistent users, and authentication event logging.

## Retesting results

### Security control verification

| Finding | Retesting evidence | Result |
| --- | --- | --- |
| NVPL-01 | Parameterized query and hash verification confirmed in source; ordinary invalid login returned HTTP 401 | Fix confirmed; dedicated SQL injection regression evidence not supplied |
| NVPL-02 | Five test accounts showed scrypt-formatted password entries; hashing, storage and verification code reviewed | Remediated and verified |
| NVPL-03 | HTTP 429 after the configured limit, zero remaining requests, user-facing warning and server logs observed | Remediated and verified |
| NVPL-04 | Controlled database exception returned HTTP 500 with a generic message; internal test detail absent from the response | Remediated and verified |

The results verify the controls within the tested scope, rather than establishing that the entire application is free of vulnerabilities.

### Functional regression testing

| Test ID | Test case | Observed result | Status |
| --- | --- | --- | --- |
| FT-01 | Login page accessibility | HTTP 200 | Passed |
| FT-02 | Administrator authentication | Administrator dashboard displayed | Passed |
| FT-03 | Regular user authentication | User dashboard displayed | Passed |
| FT-04 | Invalid credentials | HTTP 401 | Passed |
| FT-05 | Logout | HTTP 302 and browser session cookie cleared | Passed |
| FT-06 | Unauthenticated dashboard access | HTTP 302 to login | Passed |
| FT-07 | Dashboard access after logout | HTTP 302 to login | Passed |

**Functional tests passed: 7/7.** Normal browser logout behavior was verified; this does not establish server-side revocation of all previously issued session cookies.

## Screenshots and evidence

### Remediated application

| Login interface | Authenticated dashboard |
| --- | --- |
| ![NVPL login interface](evidence/remediation/03-secure-login-page.png) | ![NVPL authenticated dashboard](evidence/remediation/04-secure-dashboard.png) |

### Evidence index

| Evidence category | Repository directory |
| --- | --- |
| Baseline SQL injection | [evidence/sqli/](evidence/sqli/) |
| Baseline credential storage | [evidence/plaintext-passwords/](evidence/plaintext-passwords/) |
| Baseline rate limiting | [evidence/brute-force/](evidence/brute-force/) |
| Baseline exception handling | [evidence/error-messages/](evidence/error-messages/) |
| Remediation implementation | [evidence/remediation/](evidence/remediation/) |
| Security retesting | [evidence/retesting/](evidence/retesting/) |
| Functional regression testing | [evidence/retesting/functional/](evidence/retesting/functional/) |

Only sanitized laboratory evidence should be published. Redact session cookies, passwords, password hashes and secret values from public screenshots. Keep original evidence in a private location if needed for assessment. The directory links and image paths assume the evidence has been placed under the documented filenames.

## Local setup

These instructions launch only the remediated educational implementation. Run the commands from the repository root on Linux, using synthetic credentials that are not used on other services.

### 1. Create and activate a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
```

### 2. Configure the session secret

```bash
umask 077
export NVPL_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
```

Keep the key private. Generating a different key invalidates sessions signed with the previous key.

### 3. Create a local test user

```bash
python -m flask --app secure/app.py create-user
```

Enter a synthetic username, select the appropriate role, and choose a unique password of 12–256 characters when prompted. The password is entered without terminal echo. Repeat the command if additional laboratory accounts are required. The CLI initializes the local database if necessary.

### 4. Start the remediated application

```bash
python secure/app.py
```

Use a loopback-only binding for the local lab. The planned default address is `http://127.0.0.1:5001/login`. Confirm that the development server binds to the loopback interface before use, and do not expose it to the public internet. Keep the secret configured in the same terminal when launching the application.

## Limitations and future improvements

- This project assesses four selected weaknesses, not the full OWASP Top 10 or an exhaustive application security review.
- A dedicated SQL injection regression result remains undocumented, although the parameterized query fix was confirmed by source review.
- In-memory rate limiting resets on server restart and is not shared across multiple worker processes.
- The application uses Flask's development server and local HTTP; production requires HTTPS, secure cookie configuration and a production WSGI server.
- Further improvements include CSRF protection, shared persistent rate-limit storage, account-aware throttling, session revocation, security log retention and automated regression tests.
- Public release must exclude runtime database files, secrets, unsanitized evidence and real credentials.

## Security Assessment Report

The full security assessment report includes vulnerability analysis, risk assessment, CVSS scoring, OWASP Top 10 mapping, remediation details, retesting results and clickable evidence references.

[Download the full security assessment report (PDF)](report/NVPL-Security-Assessment-Report.pdf)

## References

- [OWASP Top 10:2025](https://top10.owasp.org/2025/)
- [OWASP SQL Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)
- [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
- [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
- [OWASP Error Handling Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html)
- [MITRE CWE-89](https://cwe.mitre.org/data/definitions/89.html) · [CWE-256](https://cwe.mitre.org/data/definitions/256.html) · [CWE-307](https://cwe.mitre.org/data/definitions/307.html) · [CWE-209](https://cwe.mitre.org/data/definitions/209.html)
- [FIRST CVSS v3.1 Specification](https://www.first.org/cvss/v3-1/specification-document)
- [FIRST CVSS v3.1 Calculator](https://www.first.org/cvss/calculator/3.1)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Werkzeug Documentation](https://werkzeug.palletsprojects.com/)
- [Flask-Limiter Documentation](https://flask-limiter.readthedocs.io/)
