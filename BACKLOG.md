# BACKLOG — wgnd-skills
### Offene Tasks für `/project-init`, `/project-review`, `/project-case`

Prio: `1` = hoch, `2` = mittel, `3` = niedrig

---

| # | Beschreibung | Prio | Entdeckt in |
| :--- | :--- | :--- | :--- |
| 1 | **`styleguide.html`: jede Tabellenzeile braucht ein eigenes Dummy-Layout.** Kombinationsregeln-Tabelle und Erweiterungen/Modifier-Tabellen verweisen bisher nur auf externe Projekt+Slide-Referenzen (z. B. `zh-tram-data: anreicherung-intro`). Kay muss jedes referenzierte Beispiel direkt im Styleguide sehen und benennen können, nicht erst im echten Projekt nachschlagen. Für jede Tabellenzeile ein eigenes gerendertes Dummy-Beispiel mit eindeutigem Bezeichner ergänzen. | 1 | 2026-07-22 (Kay-Feedback Styleguide-Ausbau) |
| 2 | **`/project-case check` DE-tauglich machen** — (a) eigene Dimension **Engineering-Qualität (ETL)** für DE-Projekte: idempotente Pipeline, Data Lineage, Schema/Join-Validierung, Datenqualitäts-Checks, reproduzierbare Master-Erzeugung. (b) **Voraussetzungen vs. Outputs trennen**: `portfolio.md`/`slides.yaml`/Views/Hub nicht als ❌-Gaps werten wenn die Pipeline noch nicht lief (sie sind Output des nächsten Schritts, nicht Mangel). | 1 | 2026-07-03 (/project-case zh-tram-data) |
| 3 | **`portfolio-summary-template.md` DE-Variante** — Blueprint aus dem zh-tram-data-Case: Key Findings → **Engineering Decisions**, Model Results → **Data Quality & Pipeline**, Recommendations → **Known Limitations**. Template um DE-Zweig ergänzen, damit engineering-first Cases nicht ins ML-Framing gezwungen werden. | 1 | 2026-07-03 (/project-case zh-tram-data) |
| 4 | **Communication Concept in `/project-review` + `/project-case` integrieren** — zielgruppengerechte Artefakte als Pflicht-Output. COMMUNICATION_CONCEPT.md als Richtlinie für alle Portfolio-Projekte. Ergebnis: Checkliste in beiden Skills die abfragt (Landing Page, Dashboard, Exports). Status 🔄: `/project-review` Schritt 3.5 + `/project-case` Mode `audit-communication` gebaut, Rest offen. | 1 | 2026-06-02 |
| 5 | **`export_artifacts.py` generalisieren + nach `project-case/scripts/` umziehen** — Script liegt noch in `zh-tram-flow/scripts/`, referenziert aber abgeschaffte Artefakte (`report.html`, `presentation.html`, `landingpage.html`) und hardcoded `zh-tram-flow`-URLs. Umschreiben auf named views (index/overview/storyview/techview), Projekt-Slug/URL parametrisieren, nbconvert-PDF-Backend testen. Zweck: PDF + Obsidian-MD + `project_summary.json` → `docs/exports/` für Zielgruppen G (Obsidian) / H (AI-Tools). | 2 | 2026-07-03 (Skill-Scan) |
| 6 | **README/`portfolio.md`/Hub-Content synchronisieren** — aktuell 3 unabhängig gepflegte Textquellen für dieselben Projekt-Fakten: `README.md` (GitHub, von Hand), `public/md/portfolio.md` (eigentlich Fakten-Referenz fürs Slide-Schreiben), `slides.yaml`s `hub.about`-Block (speist `index.html`). Keine erzwungene Konsistenz. Ziel: `portfolio.md` als einzige Fakten-Quelle, README-Kernzahlen (TL;DR) und `hub.about` daraus ableiten. | 2 | 2026-07-12 (Kay-Feedback Styleguide-v2-Review) |
| 7 | **`portfolio-readme-template.md` PNG-Fixierung entschärfen** — Z. 33–35 + 209 verlangen `public/img/*.png` als Key Visual. Gleiche Format-Fixierung wie im `/project-review` bereits behoben (PNG/SVG egal, DE-Projekte liefern SVG-Diagramme). Konsistenzhalber format-agnostisch machen. | 2 | 2026-07-03 (/project-review zh-tram-data) |
| 8 | **Mobile-Version der `index.html`-Hubs verbessern** — Responsive-Verhalten der projekt-eigenen Hub-Seiten prüfen und nachbessern. Betrifft alle portfolio-ready Projekte. | 2 | 2026-07-28 |
| 9 | **Mobile-Version der `view.html`-Seiten verbessern** — Responsive-Verhalten der Story-/Tech-/Overview-Views prüfen und nachbessern. | 2 | 2026-07-28 |
| 10 | **Alle `index.html`-Hubs: Rücklink zum zentralen Projekt-Hub ergänzen** — auf jeder Projekt-Hub-Seite unter „Weitere Ressourcen / Links" zurück zu `kw-data-proj-hub` (data.kaywiegand.de) verlinken. | 2 | 2026-07-28 |
| 11 | **Case-Output → Video-Zusammenfassung via NotebookLM** — `portfolio.md`/`slides.yaml`/Views eines Cases in NotebookLM einspeisen, Audio/Video-Summary generieren, auf YouTube hochladen und aus dem Hub verlinken. Neuer Artefakt-Typ für Zielgruppe F (Community) / E (Non-Data). | 3 | 2026-07-05 |
| 12 | **`PORTFOLIO_CHECK.md`: Konvention entscheiden.** `portfolio-check-template.md` verlangt, die Checkliste in jedes Projekt-Repo zu kopieren und auszufüllen, bevor ein Projekt als portfolio-ready gilt. Referenziert in 6 Skill-Dateien. Realität: **kein einziges der 7 Projekte hat eine**, 4 davon sind trotzdem portfolio-ready. Entweder durchsetzen (dann rückwirkend für alle) oder Template + Referenzen entfernen. Enforce-vs-Reality-Drift schließen. | 1 | 2026-08-29 (Backlog-Cleanup) |

---

> Angelegt 2026-08-29 beim Workspace-Backlog-Cleanup. Diese Items lagen vorher in `Workspace/docs/BACKLOG.md`.
