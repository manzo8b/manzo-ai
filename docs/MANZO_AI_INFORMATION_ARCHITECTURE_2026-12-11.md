# MANZO AI — Information architecture and Academy reconciliation
Date: 2026-12-11 · Baseline main: c9950826ce182ceb62caab62c357d1d4f66def8a

## Scope and invariants
Three supplied briefs are proposals, not the live curriculum. The existing inventory in theme/academy_catalog.py, product/learning-experience/labels.json and the enterprise release gate is authoritative. Do not rename routes, delete courses, fabricate durations or translate titles without checking lesson contents. Preserve the approved design system and the six featured cards. Site origin is https://manzo8b.github.io/manzo-ai/; the Spanish hub is es/academia/, not es/academy/. The site is built from release ZIPs and editorial publishers; do not edit generated pages in main. No deploy authorized by this milestone.

## Current information architecture (source-level)
- Home (IT/EN/ES)
- Learn: Academy, start from M01, glossary.
- Practise: Prompt vs Skill, technical lab, foundation exercises, critical thinking.
- Resources: learning materials, videos/slides, ACR research.
- Project: editorial method, sources, about.
- Additional public routes: course detail, research, product demos; private/auth/staging routes subject to existing noindex and release controls.
- Existing discovery: theme/build-seo.py, theme/seo-final-polish.py, theme/finalize-search-index.py; human-readable maps, canonical URLs, language sitemaps and reciprocity checks already present.
- Academy source inventory: 25 entries when enterprise educational gate is open (6 core, 18 extras, 1 gated enterprise). 25 cards per locale, not 75 different courses or 75 verified native editions. Teaching links to IT in all catalogues; retain that disclosure.

## Existing inventory and brief crosswalk
Numbers below reference the proposed 25 modules in the supplied technical brief. A partial relation is not proof of full coverage. Check lesson contents before rewriting.

| Existing ID | Existing resource | Possible brief relation |
|---|---|---|
| intro | Che cos'è davvero l'intelligenza artificiale | 01 partial |
| model | Come funziona un modello linguistico | 01–02 partial |
| prompt | Come costruire un prompt efficace | 03 direct |
| checking | Come verificare le risposte AI | 08 direct; 09 partial |
| workflow | Progettare un workflow AI | 04 direct |
| hallucinations | Allucinazioni AI e verificabilità | 08–09,14 partial |
| coding | Engineering Assurance nel coding | 17 direct; 19–21,25 partial pending review |
| numbers-charts | Numeri e grafici: quando una conclusione non regge | 14 partial |
| credits-formats | Crediti, formati e precisione | 05–07 partial |
| project-context | Contesto e memoria: portare avanti un progetto con l'IA | 02,04,07 partial |
| document-literacy | Leggere, capire e verificare documenti con l'IA | 08–10 partial |
| society | L'IA nella storia, nel lavoro e nella società | No standalone equivalent |
| prompt-primer | Che cos'è un prompt e come si scrive | 03 partial |
| prompt-skill | Prompt vs Skill | 16 direct |
| skill-workshop | Da prompt a skill | 16 practical extension |
| technical-prompts | Prompt Engineering · laboratorio tecnico | 06,14 partial |
| reliability | Modelli mentali e affidabilità dell'IA | 09,14,15 partial |
| centroni | Costruire Centroni City | 18 direct |
| build-safely | Costruire in sicurezza | 13,23,25 partial |
| autonomy | Governare l'autonomia | 12 direct; 23 partial |
| compliance | Compliance dinamica e governance continua | 12–14,25 partial |
| augmented | Intelligenza aumentata, non sostituita | 15 partial |
| human-intelligence-lab | E se domani l'IA sparisse? | 15 partial; distinct course |
| teaching | AI Teaching Lab | No standalone equivalent; Italian edition only |
| enterprise-nervous-system | Il sistema nervoso dell'impresa | 10–12 partial; 20-hour course, not an 18-minute ERP lesson |

The brief's 7/8/10 grouping and 76/105/163-minute estimates apply to its proposed modules, not this inventory. Topics 19–25 must be audited for actual coverage; do not create synthetic URLs. The enterprise course alone establishes why substituting the proposed times is misleading.

## Milestones
- IA01: reconcile inventory and add semantic CollectionPage/ItemList based on actual rendered cards, true target language, native route, type and level. Omit unverified duration. Existing pipeline verify checks generated metadata equality. No redesign.
- IA02: export full site graph from built artifact; classify indexable/public, redirects, noindex, orphaned pages, depth, broken links, duplicate intent and translated equivalents. Reuse existing sitemap and integrity checks. Require actual build evidence.
- IA03: redesign didactic routing (not visual UI): preserve three existing journeys and their prerequisite graph, audit gaps, place guided journeys before full catalog, adjust smoke-test contract explicitly. Define taxonomy independent of format; show dynamic total and active reset; progressive enhancement.
- IA04: reconcile real course titles/outcomes/skills, durations and locale availability against actual lessons, including Teaching Lab. Only author new content after gap assessment. Keep distinct course/lab/lesson identities; use real canonical routes.
- IA05: verify all canonical and reciprocal alternates; test structured data, internal links, locale sitemap coverage, accessibility with and without JS; compare deploy artifact. Search Console submission and indexing observation after approval. No promise of rich results, citation, or ranking.

## Acceptance and limitations
JSON-LD changes in IA01 describe current catalogue, not fabricated content. Gate requires one complete list in each Academy head, ordered identically to actual cards; language reflects the destination edition. Existing catalog verification also checks every target file. Full build/browser/validator not executed in this session; pending before merge. No native Spanish Teaching Lab claim, no lastmod fabrication, no production deployment.
