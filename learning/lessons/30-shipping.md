# Lesson 30: Shipping: APIs, streaming, deployment, product

> Modules: M22 · Roadmap: Phase 7 (FastAPI + streaming + web UI with clickable passages; deploy) · Owner: Thread 3 (Mind)

A philosopher nobody can reach doesn't help anyone. This lesson covers putting AristotleX behind an API and a UI, safely.

---

## 1. The API

**FastAPI** is the usual Python choice: async, typed request/response models (pydantic validation at the trust boundary), and automatic OpenAPI docs.

```
POST /v1/chat            {conversation_id, message}  → streamed answer + citations
GET  /v1/passages/{id}   → full passage text, work, locator, source, license
GET  /healthz            → liveness (for the deploy platform)
```

## 2. Streaming to the browser

**Server-Sent Events (SSE):** one HTTP response with `Content-Type: text/event-stream`, sending events as tokens arrive. It's simpler than WebSockets for one-way streaming:

```
event: token      data: {"text": "In one sense"}
event: citation   data: {"id": "NE-1097b22", "work": "Nicomachean Ethics", "loc": "1097b22"}
event: done       data: {"usage": {...}, "trace_id": "8f2a"}
```

**Cancellation:** if the user closes the tab, **cancel the upstream LLM call**. Otherwise you pay for tokens nobody reads.

## 3. Protecting the service

- **Authentication:** even a hobby deployment needs it, or strangers spend your API budget.
- **Rate limiting per user** with a **token bucket**: a bucket of capacity $C$ refills at $r$ tokens per second, and each request takes a token or gets rejected with 429.
  Limit **LLM tokens per user per day** too, not just requests.
- **Input limits:** maximum message length and conversation length.
- **Timeouts** on every external call (LLM, vector DB) and a clear error to the user.

## 4. Packaging and deployment

- **Docker:** multi-stage builds (small image), run as a non-root user, **no secrets in the image** (inject them as environment variables at runtime), pinned dependency versions.
- **Where:** container platforms (Cloud Run, Fly.io, Render) for simple deployments. Kubernetes when you have many services. Keep the vector index on persistent storage or a managed DB.
- **Health checks and graceful shutdown**, so deploys don't cut off streams mid-answer.
- **Config through the environment** (Twelve-Factor, Lesson 01). The same image runs in staging and production.

## 5. Product and UX for a citing philosopher

- **Clickable citations:** every `[NE 1097b22]` opens the passage, with work, translator and license. Trust comes from checkability.
- **Show uncertainty honestly:** "The texts I have don't settle this" is a feature.
- **Stream the answer,** and show a "searching the corpus…" state during retrieval and tool calls.
- **Feedback buttons** (feeding the online signals in Lesson 29).
- **Accessibility:** keyboard navigation, screen-reader-friendly streaming (announce politely, don't read every token), sufficient contrast.
- **Transparency:** say clearly that this is an AI portraying Aristotle, grounded in the texts it cites.

## 6. Privacy and data

Write a short privacy notice: what's stored (conversations? memory?), for how long, who can see it, and how to delete it. Store the minimum. Never send user data to third parties
beyond the LLM provider the product depends on, and know that provider's data retention terms.

## 7. Reliability

From the SRE tradition, the four golden signals to monitor: **latency, traffic, errors, saturation**. Define a simple service-level objective (e.g. 99% of turns get a first token within 2 s)
and alert on it, not on every blip.

## In AristotleX

Phase 7: FastAPI with streaming, a minimal web UI with clickable passages, caching and a cost dashboard, CI with evals, and a container deployment with observability.

## Trade-offs

- **SSE vs. WebSockets:** simpler and HTTP-native vs. two-way (needed for voice or interrupt-heavy UIs).
- **A managed platform vs. Kubernetes:** speed and simplicity vs. control. At this scale, managed wins.

## Beyond our scope

- **Multi-region deployment**, CDNs, and edge inference.
- **Payments and quotas** for a paid product.
- **Compliance regimes** (GDPR detail, SOC 2) for business customers.

## Read

1. FastAPI documentation: *Tutorial*, *StreamingResponse*, *Dependencies* (fastapi.tiangolo.com).
2. MDN Web Docs, *Using server-sent events*.
3. Google, *Site Reliability Engineering* book (free at sre.google): the chapter *Monitoring Distributed Systems* (the four golden signals).
4. Chip Huyen, *Designing Machine Learning Systems* (O'Reilly): the chapters on deployment and monitoring.
5. *The Twelve-Factor App* (12factor.net).

## Assessment

**Concepts**
1. Why cancel the upstream LLM call when the client disconnects? Estimate the waste without it.
2. Explain the token bucket. Why limit LLM tokens per user, and not only requests?
3. Name three things that must never go into a Docker image.
4. Why do clickable citations matter more for AristotleX than for a generic chatbot?

**Code**: Write `learning/exercises/ex30_bucket.py`: a `TokenBucket(capacity, refill_per_sec, clock)` with `allow(cost=1) -> bool`, using an injected clock so it's testable.
Tests: a burst up to capacity is allowed; the next request is rejected; requests are allowed again after enough simulated time.

**Design**: Sketch the full request path for one chat turn, from the browser through auth, rate limiting, the API, retrieval, the LLM and streaming back. Mark where each failure is handled and what the user sees.
