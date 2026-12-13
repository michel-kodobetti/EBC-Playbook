"""Extract the diagrams used by quiz questions from the original playbook PDF."""

import sys
from pathlib import Path

import fitz


if len(sys.argv) != 2:
    raise SystemExit("Usage: python scripts/extract-playbook-illustrations.py <playbook.pdf>")

output = Path(__file__).resolve().parents[1] / "assets" / "playbook"
output.mkdir(parents=True, exist_ok=True)

# Page numbers and rectangles refer to the supplied U15M 2025-2026 playbook.
diagrams = {
    "repli-tir": (1, (52, 174, 295, 306)),
    "repli-rebond": (1, (299, 174, 543, 306)),
    "lecca-placement": (2, (52, 155, 296, 303)),
    "lecca-mediane": (2, (300, 155, 543, 303)),
    "rouge-deux-arrieres": (4, (300, 190, 543, 415)),
    "bleu-placement": (6, (52, 190, 295, 415)),
    "bleu-trap": (8, (52, 52, 296, 280)),
    "individuelle-axe": (10, (44, 119, 296, 326)),
    "individuelle-aide": (10, (44, 438, 296, 641)),
    "noir-placement": (12, (54, 228, 295, 443)),
    "contre-attaque-sortie": (15, (367, 119, 512, 333)),
    "contre-attaque-ailier": (16, (104, 120, 239, 335)),
    "attaque-passe-coupe": (18, (300, 81, 543, 295)),
    "poste-haut-coupe": (22, (302, 126, 543, 336)),
    "petits-en-haut": (25, (52, 111, 296, 326)),
    "speciale-fond": (26, (52, 125, 296, 340)),
    "7-5-ecran": (27, (52, 111, 296, 326)),
    "7-5-shooteur": (27, (300, 111, 543, 326)),
    "remise-cote-positions": (28, (52, 155, 212, 298)),
    "remise-cote-coupe": (28, (382, 155, 543, 298)),
    "speciale-cote-phase1": (29, (52, 142, 296, 354)),
    "speciale-cote-phase3": (30, (52, 69, 296, 281)),
}

with fitz.open(sys.argv[1]) as document:
    if len(document) != 30:
        raise SystemExit("PDF inattendu : 30 pages attendues")
    for name, (page, rectangle) in diagrams.items():
        pixmap = document[page - 1].get_pixmap(
            matrix=fitz.Matrix(2, 2), clip=fitz.Rect(rectangle), alpha=False
        )
        pixmap.save(str(output / (name + ".png")))
