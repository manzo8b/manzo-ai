"""Fail-closed release manifest shared by publisher and Academy inventory."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
MANIFEST=ROOT/"editorial/learning/enterprise-nervous-system/release.json"
ROUTES={"it":"it/formazione/sistema-nervoso-impresa","en":"en/learning/enterprise-nervous-system","es":"es/formacion/sistema-nervioso-empresa"}
TITLE={"it":"Il sistema nervoso dell’impresa","en":"The enterprise nervous system","es":"El sistema nervioso de la empresa"}
LEAD={"it":"Progettare dati affidabili, flussi interoperabili e IA operativa governata","en":"Design trusted data, interoperable flows and governed operational AI","es":"Diseñar datos fiables, flujos interoperables e IA operativa gobernada"}
GATES=("source_and_legal","translation_fidelity","manual_visual_accessibility","full_site_release","owner_approval")
def ready():
    d=json.loads(MANIFEST.read_text(encoding="utf-8"))
    return d.get("schema")==1 and d.get("status")=="APPROVED" and set(d.get("gates",{}))==set(GATES) and all(isinstance(d["gates"][g],dict) and d["gates"][g].get("status")=="PASS" and all(isinstance(d["gates"][g].get(k),str) and d["gates"][g][k].strip() for k in ("reviewer","evidence")) for g in GATES)
