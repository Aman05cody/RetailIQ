# RetailIQ Commerce extension
Synthetic Indian-rupee demo storefront; independent of Olist historical BRL analytics. No real payments, fulfillment, or personal shipping information. Existing BI assets and static site under root web/ remain intact.

## Local setup (Windows/macOS/Linux)
Install Python 3.12, Node 22+ (tested Node 24), PostgreSQL 16+.
Create a NEW empty database called retailiq_commerce and a dedicated database role. Never use a SnapClass, RetainIQ, or historical warehouse connection.
1. From commerce/api create a virtual environment and install requirements.txt. Set DATABASE_URL in your shell to the isolated PostgreSQL connection string; CORS_ORIGINS=http://localhost:3000.
2. Optionally set DEMO_ADMIN_EMAIL and DEMO_ADMIN_PASSWORD (unique, private, >=12 characters), similarly DEMO_CUSTOMER_EMAIL and DEMO_CUSTOMER_PASSWORD. Do not commit these values. Use fictional email addresses. New public registrations are always customers.
3. Run python -m alembic upgrade head, python seed.py, then uvicorn main:app --host 127.0.0.1 --port 8000. Optional: set SEED_DEMO_ORDERS=1 and run python seed_orders.py only against a fresh demo account with an empty cart.
4. In commerce/store run npm ci, set NEXT_PUBLIC_API_URL=http://localhost:8000 and NEXT_PUBLIC_ANALYTICS_URL=https://retailiq-web-five.vercel.app; run npm run dev. For production export, npm run build and serve the out/ folder. Open localhost:3000.
5. API docs at localhost:8000/docs. Customer account, bag and wishlist are protected; navigate Admin only after private administrator sign-in. UI hash route /#admin is not a security boundary; server authorizes every operation.
6. Test: from repo root, install pytest/httpx/playwright and API requirements. Run python -m pytest commerce/tests/test_api.py. For real PG use TEST_DATABASE_URL for a separate disposable empty test DB and CONFIRM_DISPOSABLE_TEST_DB=yes (fixture creates and drops tables). Never use production DB. Tests are grouped; concurrency skipped if SQLite fallback. Browser smoke script uses local services in NETWORK_TEST=1 mode, CHROMIUM_PATH required. The default intercepted fallback also exists.

## Free deployment: exact configuration
- Create a **new isolated Neon Free PostgreSQL project** at neon.com (or another confirmed free provider) with DB retailiq_commerce. Use direct connection string with sslmode=require. Do not expose it to browser/README. Free Neon is subject to storage/compute/network caps and scales to zero. Render's free PostgreSQL is time-limited; do not rely on it for durable portfolio data. Do not use existing Supabase slots.
- Render dashboard: new Web Service, select RetailIQ repository, branch main, root directory commerce/api, Python runtime, free instance. Build command pip install -r requirements.txt, start command sh start.sh, health check /health. Private env DATABASE_URL (new Neon connection), DEMO_ADMIN_EMAIL, DEMO_ADMIN_PASSWORD and optional customer credentials. Set CORS_ORIGINS to exact frontend HTTPS origin. Never set wildcard or log connection string. Free backend may sleep, cold start, and share account hours; verify limits in dashboard before deploying. Do not upgrade.
- Vercel: new Hobby project **retailiq-commerce** from same GitHub repository, root commerce/store, Framework Other (static export), install npm ci, build npm run build, output out. Set NEXT_PUBLIC_API_URL to HTTPS Render service and NEXT_PUBLIC_ANALYTICS_URL to existing analytics URL. Do not replace historical project.
- Update Render CORS_ORIGINS once the Vercel hostname is known and redeploy backend. Validate TLS, /health, /docs, catalog, registration, checkout, admin, cross-account rejection, restart persistence and mobile. Then portfolio card can be updated with working links and production screenshots only.
- No paid services required. No deployment credentials supplied to Git, no new provider was created in this session.

## Architecture and design
```mermaid
flowchart LR
 UI[Next.js commerce UI] -->|HTTPS REST bearer token| API[FastAPI]
 API -->|SQLAlchemy parameterized statements| DB[(Isolated PostgreSQL)]
 API --> OP[Operational aggregates]
 UI --> HIST[Existing Olist HTML dashboards]
 OL[Olist CSVs] --> ETL[Existing Python ETL] --> WH[Historical warehouse]
 WH --> HIST
 WH --> PB[Power BI PBIP/DAX]
```
```mermaid
erDiagram
 USERS ||--o{ SESSIONS : authenticates
 USERS ||--o{ ADDRESSES : owns
 USERS ||--o{ CART : owns
 USERS ||--o{ WISHLIST : owns
 CATEGORIES ||--o{ PRODUCTS : categorizes
 PRODUCTS ||--o{ CART : selected
 PRODUCTS ||--o{ WISHLIST : saved
 USERS ||--o{ ORDERS : places
 ORDERS ||--|{ ITEMS : contains
 PRODUCTS ||--o{ ITEMS : references
 ORDERS ||--o{ EVENTS : tracks
 PRODUCTS ||--o{ MOVEMENTS : changes
 USERS ||--o{ MOVEMENTS : actor
```
Checkout locks customer and product rows in stable ID order, recalculates integer cents using current server prices, verifies stock, saves item snapshots, deducts stock, adds movement and event rows, clears cart; transaction commits atomically. Unique customer plus idempotency key ensures retries return same order. Cancellation is locked and restores stock once within allowed states. Order/addresses use owner-scoped queries; admin checks server-side role. Opaque random sessions stored as SHA-256 digests; Argon2 password hash; 8h expiration; logout revokes. In-browser sessionStorage means XSS can steal a token: avoid unsafe HTML, deploy HTTPS and tighten CSP for production. Process-local auth throttling is a demo-level safeguard; distributed rate limits and email verification are future work. Demo order records contain fictional address snapshots; no card input.

API documentation: FastAPI OpenAPI at /docs and /openapi.json. Route families: /auth, /account, /categories, /products, /cart, /wishlist, /addresses, /checkout, /orders, /admin. Historical metrics remain from Olist 2016–2018; new store metrics in INR derived from current noncancelled order items, not profit or historical BRL revenue. Popularity reflects noncancelled item quantities.
Asset provenance: product photography generated for this synthetic demo (four contact sheet assets, cropped), no brand affiliation. Product variants share illustrations. Historical attribution remains LICENSE-DATA.md.
