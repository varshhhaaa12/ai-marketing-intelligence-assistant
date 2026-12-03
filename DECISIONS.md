# Architecture and Technical Decisions

This document records the main implementation choices made for the AI Marketing Intelligence Assistant.

## 1. React with Vite for the Frontend

**Decision:** Use React with Vite.

**Reason:** React supports reusable interface components and state-driven updates. Vite provides a straightforward development server and frontend build workflow.

**Trade-off:** The frontend and backend run as separate applications during development, so API communication and CORS configuration are required.

## 2. FastAPI for the Backend

**Decision:** Use FastAPI to expose the application's API endpoints.

**Reason:** FastAPI supports request validation, clear endpoint definitions, and automatically generated API documentation through `/docs`.

**Trade-off:** The frontend must handle API loading states, errors, and network requests.

## 3. Requests and Beautiful Soup for Website Analysis

**Decision:** Use Requests to retrieve web pages and Beautiful Soup to parse HTML.

**Reason:** These tools allow the application to extract page titles, meta descriptions, headings, links, and image attributes.

**Trade-off:** JavaScript-rendered content may not appear in the downloaded HTML. Some websites may block automated requests.

## 4. Rule-Based SEO Scoring

**Decision:** Calculate the SEO score using explicit checks in `app/seo/scoring.py`.

**Reason:** A transparent rule-based score is predictable and easy to explain. The current implementation evaluates title length, meta description length, H1 count, image alt text, and internal links.

**Trade-off:** The score is a simplified indicator. It does not represent every factor used by professional search-engine ranking systems.

## 5. Gemini for AI-Generated Insights

**Decision:** Use Google's Gemini API for SEO recommendations and competitor insights.

**Reason:** The model can turn extracted audit metrics into readable explanations and practical suggestions.

**Trade-off:** AI output can vary and may contain errors. Recommendations should be checked against the actual website and audit data.

## 6. Chart.js for Data Visualization

**Decision:** Use Chart.js in the React frontend.

**Reason:** Doughnut and bar charts provide a quick visual summary of SEO scores, link distribution, and competitor metrics.

## 7. ReportLab for PDF Reports

**Decision:** Use ReportLab to generate downloadable PDF audit reports.

**Reason:** It allows the backend to create a report from the audit data and return it through an API endpoint.

## 8. Separate Modules by Responsibility

**Decision:** Keep crawling, scoring, AI recommendations, API routes, and PDF generation in separate modules.

**Reason:** This separation makes the application easier to test, debug, and extend.

## Decisions to Revisit

- Whether to add browser-based crawling for JavaScript-heavy websites.
- Whether to introduce background jobs for large or slow website audits.
- Whether to persist audit history in a database.
- Whether to add authentication and usage limits before public deployment.
- Whether to expand the SEO scoring model with additional validated checks.
