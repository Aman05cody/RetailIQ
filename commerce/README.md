# RetailIQ Commerce extension

**RetailIQ 3.0 / Studio Edit:** Original procedural Three.js PBR product viewer (dynamic bundle, mouse/keyboard controls, scroll camera, reduced motion and image fallback), editorial storefront, checkout review and dedicated admin operations. Existing production URLs: https://retail-iq-smoky.vercel.app and https://retailiq-commerce-api.onrender.com. Do not replace or reconfigure existing infrastructure. See [v3 verification and deployment notes](reports/V3_RELEASE_REPORT.md).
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
- No paid services required. No deployment credentials supplied to Git.

### Owner handoff (deployment checkpoint, 2026-12-23)

1. At https://console.neon.tech create a **Free** project named `retailiq-commerce` (Singapore if available), and create a database `retailiq_commerce`. Select the new database and its role in Connect; choose a **direct**, not pooled, connection string. Keep the generated `sslmode=require` and any supplied channel-binding option. Never share the URL in chat or commit it. Existing unrelated databases must not be reused.
2. The separate free Render service has been created: https://dashboard.render.com/web/srv-dclmbn2fngtc73d1t8m0. Open Environment, add the direct connection as `DATABASE_URL`, add a private fictional `DEMO_ADMIN_EMAIL` and unique `DEMO_ADMIN_PASSWORD` (at least 12 characters), and set `CORS_ORIGINS` to the final storefront origin (temporarily https://retailiq-commerce.vercel.app). No JWT secret is needed: sessions use opaque random tokens stored as SHA-256 digests. Save and deploy; auto-deploy is disabled until configuration is complete.
3. Startup runs Alembic upgrade, seeds the 12 synthetic products across four categories and an optional private admin, then starts Uvicorn. Normal serial restarts preserve existing catalog/accounts. Seed does not reset passwords or promote an existing customer email; use an unused private fictional address on the fresh DB. Do not manually run concurrent seed processes or drop production tables. SQLAlchemy uses pre-ping, pool size 5 and overflow 2 (up to 7 concurrent checked-out connections per API process); Alembic runs with NullPool. No separate PgBouncer required for one process.
4. At https://vercel.com/new import Aman05cody/RetailIQ into a NEW Hobby project, `retailiq-commerce`. Choose root commerce/store, framework Other, install npm ci, build npm run build, output out. Set public build variables `NEXT_PUBLIC_API_URL=https://retailiq-commerce-api.onrender.com` and `NEXT_PUBLIC_ANALYTICS_URL=https://retailiq-web-five.vercel.app`. No private variables belong in this frontend.
5. Once the final HTTPS domain is assigned, update Render `CORS_ORIGINS` to that exact origin, without a trailing slash, and redeploy. Check backend /health, /docs, /products, and verify the browser workflows before advertising the storefront. Private admin access is via /#admin after login; don't publish the credentials.
6. If updating the historical dashboard footer, redeploy ONLY the existing historical project's latest main revision with its original web root/configuration. Do not repurpose that project for commerce.

**Current production status:** Existing storefront https://retail-iq-smoky.vercel.app/ is deployed and actual public customer workflow verified. Render API is healthy at https://retailiq-commerce-api.onrender.com; isolated Neon commerce schema and persisted customer records were observed. The setup steps above are disaster-recovery/reference only—do not recreate resources. Test destructive/concurrent workflows against a separate disposable test database, never shared demo stock. Private production admin sign-in remains unverified. See [3.0 release evidence](reports/V3_RELEASE_REPORT.md).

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
