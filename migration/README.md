# Legacy address compatibility

The regular production build runs first. This reviewed overlay checks that the new URLs respond successfully before replacing mapped HTML pages with canonical, meta-refresh and JavaScript redirects. These are not HTTP 301 responses. Assets and local-data app entry points are preserved. Browser data is not transferred automatically.

To restore the previous site, revert this migration commit and redeploy.

## IA05 — MANZO AI only
The reviewed map contains 165 existing public routes, adding the 18 Human Intelligence Lab and Enterprise routes (three languages). Before overlay, the complete public inventory must equal the map and authoritative sitemap, and live targets must be checked. For the 18 additions, check canonical, indexability, language and H1. After overlay, validate every redirect and byte-preservation of every noindex page. Retire six obsolete project sitemaps and their stale robots.txt directive; the canonical host's root sitemap already lists the new MANZO AI sitemap. Preserve crawling, old assets and private pages. No HTTP 301 is claimed. This change is candidate-only until merge and deployment. Use the existing reviewed map as migration evidence. Restore via revert and redeploy if needed.
