# Web platform requirements — draft extension to v0.1.0

User requirements: responsive web application for desktop, phone and tablet; AI team available 24/7; GPT development workspace; mandatory username/password, separate SMS OTP and separate email OTP before granting access. Security details deferred to security iteration.

Proposed architecture: PWA, identity provider, API gateway, persistent orchestration and task queue, authorized CRM/PM/billing adapters, private indexed storage, voice and translation adapters, audit and monitoring. GitHub stores generic definitions only. Never put customer information, credentials or OTPs in public repository.

Proposed controls: no public signup, HTTPS, encryption at rest, rate limits, session expiration/revocation, RBAC, tenant isolation, recovery and audit. SMS and email verification are not necessarily independent authentication factors; assess phishing-resistant options in security iteration.

Availability target proposed: 99.9%; not an achieved SLA. Deployment, authentication services and autonomous runtime are not implemented. ChatGPT Space is documentation and development only, not a hosted custom application.

```mermaid
flowchart TD
 U[Desktop Phone Tablet] --> P[PWA]
 P --> I[Identity Service]
 I --> A[Password]
 A --> S[SMS OTP]
 S --> E[Email OTP]
 E --> G[API Gateway]
 G --> O[Agent Orchestrator]
 O --> Q[Persistent Task Queue]
 O --> T[Authorized Tools and Private Knowledge]
```
