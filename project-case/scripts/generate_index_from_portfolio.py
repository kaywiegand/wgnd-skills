#!/usr/bin/env python3
"""
Generate public/index.html (Portfolio-Hub) from portfolio.md + slides.yaml + index-template.html.

Input:   public/md/portfolio.md   (Project-Block: name, slug, period, dashboard)
         public/md/slides.yaml    (hub: headline_kpis_from, view_order, view_cards)
         skills/project-case/templates/index-template.html  (Layout, {{...}}-Platzhalter — im Skill, nicht im Projekt)
Output:  public/index.html

Dynamische Werte aus portfolio.md + slides.yaml; Layout/Design aus dem Template.
Die Hero-KPIs und View-Karten werden aus slides.yaml gerendert statt im Template
hartcodiert zu sein — sonst driftet der Hub-Inhalt unbemerkt von den Slides weg
(gefunden 2026-07-01: identische KPIs standen doppelt in Template und slides.yaml).

Run:     python scripts/generate_index_from_portfolio.py
"""

import json
import re
import sys
from pathlib import Path

import yaml

BASE          = Path.cwd()  # invoked from the project root, matches skill calling convention
MD_PATH       = BASE / "public" / "md" / "portfolio.md"
SLIDES_PATH   = BASE / "public" / "md" / "slides.yaml"
JSON_DIR      = BASE / "public" / "json"
# Layout lebt im Skill (projektübergreifend einheitlicher Hub), nicht im Projekt.
TEMPLATE_PATH = Path(__file__).parent.parent / "templates" / "index-template.html"
OUT_PATH      = BASE / "public" / "index.html"

GITHUB_USER   = "kaywiegand"   # Workspace-Owner (stabil)

_SENTIMENT_CLASS = {"positive": "positive", "negative": "negative", "warning": "warning"}


def parse_project(md_text: str) -> dict:
    """Read the fenced code block under '## Project' into a dict."""
    m = re.search(r"## Project\s*```(.*?)```", md_text, re.DOTALL)
    if not m:
        raise SystemExit("❌ '## Project'-Block in portfolio.md nicht gefunden.")
    result = {}
    for line in m.group(1).strip().splitlines():
        if ":" in line:
            key, _, val = line.partition(":")
            result[key.strip()] = val.strip()
    return result


def find_slide(registry: dict, slide_id: str) -> dict:
    for chapter in registry["chapters"]:
        for slide in chapter["slides"]:
            if slide["id"] == slide_id:
                return slide
    raise SystemExit(f"❌ hub.headline_kpis_from='{slide_id}' — keine Slide mit dieser ID gefunden.")


def render_headline_kpis(registry: dict) -> str:
    hub = registry["hub"]
    slide = find_slide(registry, hub["headline_kpis_from"])
    figures = next(c for c in slide["content"] if c["type"] == "figures")["items"]

    html = ""
    for fig in figures:
        cls = "kpi " + _SENTIMENT_CLASS.get(fig.get("sentiment", ""), "")
        html += f'      <div class="{cls.strip()}">\n'
        html += f'        <div class="v">{fig["value"]}</div>\n'
        html += f'        <div class="l">{fig["label"]}</div>\n'
        html += '      </div>\n'
    return html


def count_slides(view: str) -> int:
    """Slide-Anzahl der View aus dem bereits generierten storyline-JSON zählen
    (generate_json_from_slides.py läuft vor diesem Script, siehe Makefile) — kein
    eigenes view_composition-Filtering duplizieren."""
    json_path = JSON_DIR / f"storyline-{view}.json"
    data = json.loads(json_path.read_text(encoding="utf-8"))
    return sum(len(chapter["slides"]) for chapter in data["chapters"])


# ── Kanonische View-Definitionen ───────────────────────────────────────────
# Was Overview, TechView und StoryView leisten, ist eine Portfolio-Entscheidung
# und keine Projektfrage. Die Karten auf dem Hub versprechen es dem Leser, also
# stehen die Texte hier und nicht in jeder slides.yaml einzeln.
#
# Kay 2026-08-29: bis hierher schrieb jedes Projekt seine eigene Beschreibung,
# entsprechend unterschiedlich fielen sie aus -- und mit ihnen die Vorstellung
# davon, was eine TechView eigentlich zeigt.
#
#   Overview    Ausgangslage, Frage, Ergebnis, Empfehlung. Keine Methodik.
#   TechView    Der Bauweg: Aufbereitung, Features, Modellwahl, Evaluation.
#               Dieselbe Reihenfolge wie die Arbeit, mit technischer Tiefe.
#   StoryView   Der vollstaendige Bogen inklusive der erzaehlenden Kapitel,
#               die in der TechView nichts verloren haben.
#
# Ein Projekt darf einzelne Felder in hub.view_cards ueberschreiben -- etwa den
# Stack in der TechView-Beschreibung. Fehlt ein Feld, greift der Standard hier.
DEFAULT_VIEW_CARDS = {
    "overview": {
        "kicker": "Overview",
        "label": "Basic Information",
        "description": "Ergebnis und Handlungsempfehlungen für Stakeholder. "
                       "Die kürzeste Fassung, ohne Methodik.",
        "badge": "HR · Business",
        "badge_class": "blue",
    },
    "techview": {
        "kicker": "Tech View",
        "label": "Technical Insights",
        "description": "Technischer Deep-Dive für Data Scientists. Aufbereitung, "
                       "Feature-Engineering, Modellauswahl und Evaluation im Detail.",
        "badge": "Data Science",
        "badge_class": "dark",
    },
    "storyview": {
        "kicker": "Story View",
        "label": "Detailed Description",
        "description": "Der gesamte Weg von der Ausgangslage über die Analyse bis zu "
                       "den Empfehlungen. Portfolio-Vollansicht.",
        "badge": "Portfolio",
        "badge_class": "purple",
    },
}


def render_view_cards(registry: dict) -> str:
    hub = registry["hub"]

    html = ""
    for view in hub["view_order"]:
        # Standard aus DEFAULT_VIEW_CARDS, projektspezifische Felder gewinnen.
        card = {**DEFAULT_VIEW_CARDS.get(view, {}),
                **hub.get("view_cards", {}).get(view, {})}
        missing = [k for k in ("kicker", "label", "description", "badge", "badge_class")
                   if k not in card]
        if missing:
            raise SystemExit(f"❌ view_cards['{view}']: {missing} fehlen und haben "
                             f"keinen Standard in DEFAULT_VIEW_CARDS")
        n_slides = count_slides(view)
        slide_label = "Slide" if n_slides == 1 else "Slides"
        html += f'      <a href="{view}.html" class="view-card {view}">\n'
        html += f'        <div class="view-label">{card["kicker"]}</div>\n'
        html += f'        <h3>{card["label"]}</h3>\n'
        html += f'        <p class="view-desc">{card["description"]}</p>\n'
        html += '        <div class="view-meta">\n'
        html += f'          <span class="view-count">{n_slides} {slide_label}</span>\n'
        html += f'          <span class="view-badge {card["badge_class"]}">{card["badge"]}</span>\n'
        html += '        </div>\n'
        html += '      </a>\n'
    return html


def render_about(hub: dict) -> str:
    """Render die 'Das Projekt'-Absätze aus hub.about (Liste von {label, text}) in zwei
    Spalten — fette Zwischenüberschrift (block, kein <br> nötig), Text normal darunter.

    Items werden explizit per Python auf zwei Spalten-<div>s aufgeteilt (linke Spalte
    bekommt bei ungerader Anzahl das zusätzliche Item) statt CSS-Balancing zu
    überlassen — damit ist links immer >= rechts, deterministisch für jede Item-Zahl,
    nicht vom Browser-Spaltenausgleich abhängig (Kay-Feedback: rechts lief länger als
    links). Jede Spalte ist ein eigener Block, Items stacken nach ihrer eigenen Höhe —
    kein CSS-Grid mit erzwungener gleicher Zeilenhöhe."""
    items = hub.get("about", [])
    split = -(-len(items) // 2)  # ceil(n/2) -> linke Spalte gleich lang oder länger
    columns = [items[:split], items[split:]]
    html = '    <div class="about-grid">\n'
    for col in columns:
        html += '      <div class="about-col">\n'
        for para in col:
            label = para.get("label", "")
            text = para.get("text", "")
            strong = f"<strong>{label}</strong>" if label else ""
            html += f'        <div class="about-item">{strong}{text}</div>\n'
        html += '      </div>\n'
    html += '    </div>\n'
    return html


def render_quick_links(hub: dict, repo_url: str) -> str:
    """GitHub-Repo immer zuerst, danach projektspezifische hub.quick_links ({href, label})."""
    links = [{"href": repo_url, "label": hub.get("repo_link_label", "GitHub-Repo")}]
    links += hub.get("quick_links", [])
    html = ""
    for link in links:
        html += f'        <a href="{link["href"]}" class="quick-link" target="_blank">{link["label"]}</a>\n'
    return html


def main() -> None:
    if not MD_PATH.exists():
        raise SystemExit(f"❌ {MD_PATH} nicht gefunden.")
    if not SLIDES_PATH.exists():
        raise SystemExit(f"❌ {SLIDES_PATH} nicht gefunden.")
    if not TEMPLATE_PATH.exists():
        raise SystemExit(f"❌ {TEMPLATE_PATH} nicht gefunden.")

    project = parse_project(MD_PATH.read_text(encoding="utf-8"))
    registry = yaml.safe_load(SLIDES_PATH.read_text(encoding="utf-8"))

    name   = project.get("name", "Portfolio Project")
    slug   = project.get("slug", "")
    period = project.get("period", "")
    dash   = project.get("dashboard", "").strip()

    repo_url = f"https://github.com/{GITHUB_USER}/{slug}" if slug else f"https://github.com/{GITHUB_USER}"
    user_url = f"https://github.com/{GITHUB_USER}"

    hub = registry.get("hub", {})

    replacements = {
        "{{PROJECT_NAME}}":    name,
        "{{PERIOD}}":          period,
        "{{TAGLINE}}":         hub.get("tagline", ""),
        "{{SUBTITLE}}":        hub.get("subtitle", ""),
        "{{FOOTER_TAGLINE}}":  hub.get("footer_tagline", hub.get("tagline", "")),
        "{{ABOUT}}":           render_about(hub),
        "{{QUICK_LINKS}}":     render_quick_links(hub, repo_url),
        "{{GITHUB_REPO_URL}}": repo_url,
        "{{GITHUB_USER_URL}}": user_url,
        "{{DASHBOARD_URL}}":   dash or repo_url,   # Fallback: Repo, falls kein Dashboard
        "{{HEADLINE_KPIS}}":   render_headline_kpis(registry),
        "{{VIEW_CARDS}}":      render_view_cards(registry),
    }

    html = TEMPLATE_PATH.read_text(encoding="utf-8")
    for key, val in replacements.items():
        html = html.replace(key, val)

    leftover = re.findall(r"\{\{[A-Z_]+\}\}", html)
    if leftover:
        print(f"⚠️  Unersetzte Platzhalter: {sorted(set(leftover))}", file=sys.stderr)

    OUT_PATH.write_text(html, encoding="utf-8")
    print(f"✅ Wrote: {OUT_PATH}")
    print(f"   name={name} · period={period} · dashboard={dash or '(Fallback: Repo)'}")


if __name__ == "__main__":
    main()
