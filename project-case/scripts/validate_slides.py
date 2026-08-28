#!/usr/bin/env python3
"""
Validiert public/md/slides.yaml gegen das, was der Renderer tatsächlich versteht.

Warum es das gibt (Kay 2026-08-28): Die Schema-Regeln standen in build-pipeline.md, wurden
beim Schreiben einer slides.yaml aber nicht gelesen — Prosa-Regeln in einer Doku, die der
gerade ausgeführte Schritt nicht namentlich nennt, werden übersprungen. Der Renderer wirft
bei falschen Feldnamen meist keinen Fehler, sondern rendert still das Falsche. Vier solcher
Fehler kosteten im Telefonica-Case je eine Korrekturrunde nach dem Review.

Dieses Skript macht aus den Regeln ein Tor: Fehler brechen den Build ab, Warnungen nicht.

Die Liste gültiger content-Typen wird aus generate_html_from_json.py gelesen, nicht hier
gepflegt — sie kann damit nicht auseinanderlaufen.

Aufruf aus dem Projekt-Root:
    uv run python <SKILL>/scripts/validate_slides.py

Wird zusätzlich von generate_json_from_slides.py automatisch aufgerufen, damit man auch
ohne expliziten Aufruf nicht an der Prüfung vorbeikommt.
"""

import re
import sys
from pathlib import Path

import yaml

BASE = Path.cwd()
SLIDES_PATH = BASE / "public" / "md" / "slides.yaml"
IMG_DIR = BASE / "public" / "img"
RENDERER = Path(__file__).resolve().parent / "generate_html_from_json.py"

# Pflicht- und erlaubte Felder je content-Typ. Quelle: render_content_item() im Renderer.
# "required" = ohne das Feld rendert der Block leer. "optional" = wird gelesen, darf fehlen.
ITEM_SCHEMA: dict[str, dict[str, set[str]]] = {
    "figures":            {"required": {"items"}, "optional": set(), "item_keys": {"value", "label", "sentiment"}},
    "statement":          {"required": {"text"},  "optional": {"layout", "copy", "align", "sentiment"}, "item_keys": set()},
    "comparison_table":   {"required": {"columns", "rows"}, "optional": set(), "item_keys": set()},
    "box_grid":           {"required": {"items"}, "optional": {"heading"}, "item_keys": {"text", "highlight"}},
    "recommendations":    {"required": {"items"}, "optional": set(), "item_keys": {"category", "title", "points"}},
    "contrasts":          {"required": {"items"}, "optional": set(), "item_keys": {"topic", "assumption", "finding"}},
    "sections":           {"required": {"items"}, "optional": {"layout", "numbered", "heading"}, "item_keys": {"label", "points"}},
    "chart_refs":         {"required": {"items"}, "optional": {"layout", "width"}, "item_keys": {"source", "label", "caption", "bullets", "width"}},
    "agenda":             {"required": {"items"}, "optional": {"grouped"}, "item_keys": set()},
    "steps":              {"required": {"items"}, "optional": {"heading"}, "item_keys": set()},
    "code":               {"required": {"items"}, "optional": {"layout"}, "item_keys": {"code", "label", "caption", "bullets"}},
}

errors: list[str] = []
warnings: list[str] = []


def err(msg: str) -> None:
    errors.append(msg)


def warn(msg: str) -> None:
    warnings.append(msg)


def renderer_types() -> set[str]:
    """Alle content-Typen, die der Renderer kennt — direkt aus dessen Quelltext."""
    if not RENDERER.exists():
        return set()
    src = RENDERER.read_text(encoding="utf-8")
    return set(re.findall(r'item_type == "([a-z_]+)"', src))


def check_top_level(reg: dict) -> None:
    if "meta" in reg and "view_meta" not in reg:
        err("Top-Level 'meta:' gefunden — der Generator liest 'view_meta:'. "
            "Der Block wird sonst still ignoriert und die Views haben keine Metadaten.")
    for key in ("chapters", "view_composition"):
        if key not in reg:
            err(f"Pflicht-Block '{key}:' fehlt in slides.yaml.")
    if "hub" not in reg:
        warn("Kein 'hub:'-Block — public/index.html wird ohne Inhalt generiert.")

    known_types = renderer_types()
    unknown_in_schema = known_types - set(ITEM_SCHEMA) - {"note", "view_teaser"}
    if unknown_in_schema:
        warn("Der Renderer kennt Typen, die dieses Skript nicht prüft: "
             + ", ".join(sorted(unknown_in_schema)))


def check_item(item: dict, where: str, known_types: set[str]) -> None:
    t = item.get("type")
    if not t:
        err(f"{where}: content-Item ohne 'type'.")
        return
    if known_types and t not in known_types:
        err(f"{where}: unbekannter content-Typ '{t}' — der Renderer gibt dafür "
            f"'Unknown content type' aus.")
        return
    schema = ITEM_SCHEMA.get(t)
    if not schema:
        return

    for field in schema["required"]:
        if field not in item:
            err(f"{where} [{t}]: Pflichtfeld '{field}' fehlt.")

    allowed = schema["required"] | schema["optional"] | {"type"}
    for field in item:
        if field not in allowed:
            err(f"{where} [{t}]: Feld '{field}' kennt der Renderer nicht. "
                f"Erlaubt: {', '.join(sorted(allowed - {'type'}))}.")

    # --- typspezifische Fallen ---
    if t == "statement" and item.get("layout") not in ("wide", "lead_copy"):
        warn(f"{where} [statement]: ohne 'layout: wide' bleibt der Text auf 860px gekappt.")

    if t == "comparison_table":
        for i, row in enumerate(item.get("rows") or []):
            if not isinstance(row, dict):
                err(f"{where} [comparison_table] Zeile {i + 1}: muss ein Objekt mit 'cells:' sein, "
                    f"keine reine Liste. Sonst bricht der Renderer mit AttributeError ab.")
            elif "cells" not in row:
                err(f"{where} [comparison_table] Zeile {i + 1}: 'cells:' fehlt.")

    if t == "chart_refs":
        if item.get("layout") not in (None, "image_left", "image_right"):
            err(f"{where} [chart_refs]: layout '{item.get('layout')}' gibt es nicht — "
                f"erlaubt sind image_left und image_right.")
        for ch in item.get("items") or []:
            if not isinstance(ch, dict):
                continue
            src = str(ch.get("source", ""))
            if src.startswith("img/"):
                err(f"{where} [chart_refs]: source '{src}' beginnt mit 'img/'. "
                    f"_img_src() setzt das Präfix selbst — das ergibt 'img/{src}' und der Chart bleibt leer. "
                    f"Richtig: '{src[4:]}'.")
            elif src:
                name = src if re.search(r"\.\w{2,4}$", src) else src + ".png"
                if IMG_DIR.exists() and not (IMG_DIR / name).exists():
                    err(f"{where} [chart_refs]: public/img/{name} existiert nicht.")

    for key in ("items",):
        item_keys = schema.get("item_keys") or set()
        if not item_keys:
            continue
        for entry in item.get(key) or []:
            if isinstance(entry, dict):
                extra = set(entry) - item_keys
                if extra:
                    err(f"{where} [{t}]: Item-Feld(er) {sorted(extra)} kennt der Renderer nicht. "
                        f"Erlaubt: {', '.join(sorted(item_keys))}.")


def check_slides(reg: dict) -> None:
    known_types = renderer_types()
    seen_ids: set[str] = set()
    views_declared = set(reg.get("view_composition", {}))
    closing_slides = []
    title_slides = []

    for chapter in reg.get("chapters") or []:
        ch_id = chapter.get("id", "?")
        for slide in chapter.get("slides") or []:
            sid = slide.get("id", "?")
            where = f"{ch_id}/{sid}"

            if sid in seen_ids:
                err(f"{where}: Slide-ID '{sid}' kommt mehrfach vor.")
            seen_ids.add(sid)

            for v in slide.get("views") or []:
                if v not in views_declared:
                    err(f"{where}: View '{v}' taucht in keiner view_composition auf.")

            if slide.get("layout") in ("image_left", "image_right"):
                err(f"{where}: 'layout: {slide['layout']}' steht auf der Slide. "
                    f"Es gehört auf das chart_refs-Item, sonst greift es nicht und der Chart "
                    f"rendert über die volle Breite.")

            role = slide.get("role")
            if role == "closing":
                closing_slides.append(slide)
                if slide.get("layout") != "split":
                    err(f"{where}: closing-Slide ohne 'layout: split' — dann fehlt der "
                        f"Zwei-Spalten-Abbinder (Text links, Links rechts).")
            if role == "title":
                title_slides.append(slide)

            for item in slide.get("content") or []:
                check_item(item, where, known_types)

    for ch_id in {c for ids in reg.get("view_composition", {}).values() for c in ids}:
        if ch_id not in {c.get("id") for c in reg.get("chapters") or []}:
            err(f"view_composition referenziert unbekanntes Kapitel '{ch_id}'.")

    if len(closing_slides) > 1:
        warn(f"{len(closing_slides)} closing-Slides. Eine gemeinsame für alle Views verhindert Drift "
             f"(views: [overview, storyview, techview]).")
    elif not closing_slides:
        warn("Keine closing-Slide gefunden.")

    # Title-Sublines müssen über die Views hinweg identisch sein
    sublines = {tuple(s.get("subtitle") or []) for s in title_slides}
    if len(sublines) > 1:
        err("Die Title-Slides der Views haben unterschiedliche Sublines. Titel und Subline "
            "müssen identisch sein (nur die KPIs dürfen sich unterscheiden) — sonst fällt der "
            "Unterschied beim Durchklicken Hub → Title → Ende sofort auf.")


def main() -> int:
    if not SLIDES_PATH.exists():
        print(f"❌ {SLIDES_PATH} nicht gefunden.")
        return 1
    reg = yaml.safe_load(SLIDES_PATH.read_text(encoding="utf-8"))

    check_top_level(reg)
    check_slides(reg)

    for w in warnings:
        print(f"⚠️  {w}")
    for e in errors:
        print(f"❌ {e}")

    if errors:
        print(f"\n{len(errors)} Fehler, {len(warnings)} Warnungen. "
              f"Schema-Referenz: build-pipeline.md, Abschnitte 1c und 1d.")
        return 1
    print(f"✅ slides.yaml valide ({len(warnings)} Warnungen).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
