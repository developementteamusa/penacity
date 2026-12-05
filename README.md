# Penacity — independent redesign concept

Next.js App Router (JavaScript only), Tailwind CSS, Lucide, FastAPI and MongoDB. This is not the official Penacity website. Brand mark is an original shield-inspired concept, and the generated photographs depict fictional subjects, not actual personnel. Approve branding, names, address, certification status, service claims, privacy and terms before publication.

## Local development

Prerequisites: Node.js 20+, Python 3.11+, MongoDB local or Atlas.

1. In backend, copy .env.example to .env and configure MONGODB_URI and MONGODB_DATABASE.
2. Run:
   ```bash
   cd backend
   python -m venv .venv
   # Windows: .venv\Scripts\activate
   # macOS/Linux: source .venv/bin/activate
   pip install -r requirements.txt
   uvicorn main:app --reload --port 8000
   ```
3. In another terminal:
   ```bash
   cd frontend
   npm ci
   # Copy .env.example to .env.local (API_BASE_URL points to FastAPI)
   npm run dev
   ```
4. Open http://localhost:3000. API docs: http://localhost:8000/docs.

Routes: /, /about, /services, /government, /fedservices, /careers, /contact, /quote, /privacy, /terms.

The root layout keeps the sticky header and shared footer mounted through client navigation. The full footer stays at the bottom of the document, with a fixed compact copyright/CTA strip visible throughout navigation so it does not obstruct mobile content.

## Data flow

Browser → same-origin Next.js rewrite /api/forms/* → FastAPI /api/* → MongoDB.
Career applications, quote requests and contact messages use separate collections. No data is stored when validation or insertion fails. The resume field accepts a link, not a file. Do not submit confidential or classified information.

## Verification
```bash
cd frontend && npm run build
cd ../backend && pytest -q
```
Tests exercise the API using a fake database; configure MongoDB for a live persistence check.

## Production checklist
Deploy Next.js and FastAPI separately behind HTTPS; configure API_BASE_URL at build/deployment, keep FastAPI private where possible, enforce reverse-proxy request size and rate limits, add bot protection, secret management, MongoDB TLS and least-privilege credentials, monitoring, backups, retention and deletion controls. Review legal copy and official company assets. The concept is not deployed and does not contact Penacity.

## Generated assets
Built-in AI generation: dark orange/navy server corridor (wide hero), security operations center, secure microchip, military cyber operations, night city skyline, fictional cybersecurity team, and four fictional editorial leadership headshots. All are optimized WebP at frontend/public/images. These are illustrative, not documentary photographs.

Optional browser smoke test: install Playwright in Python, run `playwright install chromium`, start frontend on port 3000 and run `python tests/ui_smoke.py`. It mocks the form HTTP response and does not send actual personal data.

## Verified in development
- Next.js 15.5.29 production build: successful.
- All ten routes returned HTTP 200.
- Chromium smoke check: desktop and 390px mobile routes, no horizontal overflow, hamburger navigation closes after selection, mocked Careers success toast and no page exceptions.
- Two backend tests passed (separate collection writes, consent and spam validation, unavailable database response, invalid content type).
- No live MongoDB credentials were provided, so real database persistence was not verified.
- Preview screenshots are in previews/.
