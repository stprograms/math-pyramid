# Mathematik-Pyramiden-Generator

Ein Kommandozeilenprogramm, das zufällige Mathematikpyramiden-Rätsel als SVG-, PNG- oder PDF-Datei speichert. Jeder Stein ist die Summe der zwei Steine direkt darunter. Ein konfigurierbarer Prozentanteil der Blöcke wird zufällig ausgelassen; dadurch kann ein Rätsel mehrere Lösungen haben.

## Voraussetzungen

- Python 3.10 oder neuer
- [uv](https://docs.astral.sh/uv/)

## Verwendung

```bash
uv run mathe-pyramide
uv run mathe-pyramide --base 6 --max 12 --empty 40 --format png --output-dir bilder
uv run mathe-pyramide --count 12 --format pdf
```

Optionen:

- `--base`: Anzahl der Zahlen in der untersten Reihe (Standard: `10`, mindestens `2`)
- `--max`: maximaler Wert der zufälligen Basiszahlen, inklusive (Standard: `9`, mindestens `0`)
- `--empty`: Anteil der leeren Blöcke in Prozent (Standard: `50`, gültig: `0` bis `100`; auf ganze Blöcke gerundet)
- `--count`: Anzahl der zu erzeugenden Rätsel (Standard: `1`; bei SVG/PNG als einzelne Dateien, bei PDF auf Arbeitsblattseiten)
- `--format`: `svg`, `png` oder `pdf` (Standard: `svg`; PDF verwendet automatisch A4-Seiten und verteilt große Mengen auf mehrere Seiten, damit die Pyramiden lesbar bleiben)
- `--output-dir`: Ordner für die erzeugten Bilder (Standard: `output`; wird bei Bedarf angelegt)

Die erzeugte Datei erhält einen eindeutigen Zeitstempel im Namen. Installation und Tests:

```bash
uv sync
uv run pytest
uv run pytest tests/test_render.py::test_save_pdf_automatically_paginates -v
```

## Lizenz

Dieses Projekt steht unter der [MIT-Lizenz](LICENSE).
