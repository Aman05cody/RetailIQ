# RetailIQ 3.0 — Midnight & Tide / Studio Edit

## Scope
Frontend-only redesign of the existing Next.js static-export storefront, preserving the FastAPI contracts, production Neon database, existing Render service, all historical BI assets, and existing URLs. No provider, schema, backend, seeding, or warehouse migration was changed. Native Power BI verification is still a Windows task. No paid resources.

## Graphics and design
- Original procedural over-ear headphone illustration in `store/app/Flagship.tsx`: beveled extruded arch, lathed ear shells, rounded cushions, metallic/semi-matte material layers. No external model or GPU service. Intended as a stylized representation of the existing synthetic Studio Wireless Headphones, not a hardware specification.
- Three.js 0.180, standard physically based materials, PMREM RoomEnvironment reflections, ACES tone mapping, warm key and teal rim lights, CSS studio/contact shadow, perspective camera, auto rotation, direct pointer drag, keyboard arrows, pause/reset, scroll camera interpolation. Dynamic import, capped device pixel ratio, visibility gating, responsive canvas and photograph fallback. Reduced-motion preference starts the model paused.
- Editorial typography and catalog category photography (existing original synthetic product assets), responsive themes, real backend results, product quantity and supported 3D detail toggle. Revised auth, checkout review and status messaging; dedicated admin sidebar, inventory table and actual operational aggregates. Historical Intelligence hub is explicitly separate, with attribution.
- GET retries are bounded (up to two attempts; timeout per attempt); writes are never automatically replayed. Checkout manual retries use the existing idempotency key until cart/address changes; server remains the authority.
- No new third-party media or external font fetch. No claim of real trademark/product specifications.

## Verification (actual)
- Next.js optimized static export and TypeScript: PASS. Ten emitted JS chunks total approximately 324 KB gzip when all are fetched, including 132 KB gzip largest chunk (not a measured initial page transfer).
- Fresh isolated local PostgreSQL API suite: 6 passed; dependency deprecation warnings only.
- Real local HTTP Chromium + FastAPI + PostgreSQL: 18 recorded groups passed, zero uncaught page errors; 390/768/1024/1440 widths, 3D drag/reset, reduced motion, WebGL-unavailable fallback, customer registration/address/wishlist/cart/checkout/login persistence/cancellation, admin metrics/status and stock adjustment. See v3_browser_results.json. Local screenshots show synthetic isolated test records.
- Existing public FastAPI /health HTTP 200; catalog 12 active products via API; CORS preflight exact https://retail-iq-smoky.vercel.app, HTTP 200; anonymous admin 401.
- Authorized Neon project `retailiq_commerce`, free organization, PostgreSQL 18, production branch and retailiq_commerce database observed via read-only catalog; commerce tables + alembic_version present. No writes via Neon connector; direct SQL revision query was rejected by connector, exact revision not independently inspected.
- Production API synthetic customer: 11 checks passed including signup/login/logout, persisted wishlist/cart/address, customer admin rejection 403, priced checkout, duplicate replay returned same order, history, cancel and stock restoration 46 -> 45 -> 46. One synthetic test customer/address and cancelled order retained; no real PII. See v3_production_api_results.json. It is an opt-in API smoke run, not a verification of the new public UI.
- Existing historical URL HTTP 200. Existing commerce production browser was reachable and rendered old storefront before push. Frontend deploy requires existing Vercel import to follow main; connector did not expose the project. Public new UI verification and portfolio publication gated on seeing the new production revision.

## Known limitations
Procedural 3D is stylized, not a detailed GLB scan; no photorealistic ray tracing. Mobile/software WebGL may have lower frame rate, and no cross-device FPS benchmark is claimed. Actual production admin sign-in was not tested without private provisioning; admin protected workflow verified locally. No automatic updates from storefront into historical Olist. No server restart or destructive/concurrency testing on production; local PostgreSQL concurrency suite passed. Admin order/customer/movement lists reflect API limits, not exhaustive analytics when data exceeds those limits. Read-only recruiter admin access remains unimplemented; no public privileged credentials.

## Deploy
Existing Vercel project (do not replace it): https://retail-iq-smoky.vercel.app — GitHub main, root commerce/store, npm ci, npm run build, out; preserve existing NEXT_PUBLIC_API_URL and NEXT_PUBLIC_ANALYTICS_URL. Existing Render and Neon remain unchanged. If Vercel does not auto-deploy latest main, open its dashboard, Deployments, select new GitHub commit and deploy production using existing settings.
