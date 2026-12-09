"""Explainable farming-zone ranker for the Lightning Fury Javazon baseline."""
from __future__ import annotations
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD_PATH = ROOT / "data" / "builds" / "javazon_lightning_fury.json"
AREAS_PATH = ROOT / "data" / "areas" / "javazon_farming.json"

WEIGHTS = {
    "general": {"density": .25, "lightning_match": .25, "loot": .20, "travel": .10, "risk": -.10, "confidence": .10},
    "runes": {"rune_focus": .35, "density": .15, "lightning_match": .15, "travel": .15, "risk": -.10, "confidence": .10},
    "xp": {"xp": .30, "density": .20, "lightning_match": .15, "travel": .10, "risk": -.15, "confidence": .10},
    "loot": {"loot": .30, "density": .20, "lightning_match": .15, "travel": .10, "risk": -.15, "confidence": .10},
}

def load_knowledge(build_path=BUILD_PATH, areas_path=AREAS_PATH):
    build = json.loads(Path(build_path).read_text(encoding="utf-8"))
    areas = json.loads(Path(areas_path).read_text(encoding="utf-8"))
    if build.get("id") != areas.get("profile_id"):
        raise ValueError("Le profil de build ne correspond pas au fichier de zones")
    return build, areas

def score_area(area, objective="general"):
    if objective not in WEIGHTS:
        raise ValueError(f"Objectif inconnu : {objective}")
    weights = WEIGHTS[objective]
    raw = 0.0
    reasons = []
    for field, weight in weights.items():
        value = float(area[field])
        if field == "confidence":
            contribution = (value * 5.0) * weight
        else:
            contribution = value * weight
        raw += contribution
        if contribution > 0:
            reasons.append((contribution, field, value))
    # Normalize against the theoretical minimum/maximum for this objective.
    # This keeps the display genuinely on a 0..100 scale despite negative risk weights.
    minimum = sum((1.0 if weight > 0 else 5.0) * weight for weight in weights.values())
    maximum = sum((5.0 if weight > 0 else 1.0) * weight for weight in weights.values())
    score = 100.0 * (raw - minimum) / (maximum - minimum) if maximum > minimum else 0.0
    score = max(0.0, min(100.0, score))
    reasons.sort(reverse=True)
    return {
        "id": area["id"],
        "name": area["name"],
        "score": round(score, 1),
        "confidence": area["confidence"],
        "reasons": [f"{field}={value}" for _, field, value in reasons[:3]],
        "caution": area["notes"],
        "tags": area["tags"],
    }

def rank_areas(objective="general", areas_path=AREAS_PATH):
    areas = json.loads(Path(areas_path).read_text(encoding="utf-8"))["areas"]
    ranked = [score_area(area, objective) for area in areas]
    return sorted(ranked, key=lambda item: (item["score"], item["confidence"]), reverse=True)

def main():
    parser = argparse.ArgumentParser(description="Classe les zones de farm pour une Javazon Lightning Fury.")
    parser.add_argument("--objective", choices=sorted(WEIGHTS), default="general")
    parser.add_argument("--json", action="store_true", help="sortie JSON")
    args = parser.parse_args()
    build, _ = load_knowledge()
    result = {
        "build": build["name"],
        "objective": args.objective,
        "warning": "Scores qualitatifs de départ, pas des probabilités de drop ni des données live.",
        "areas": rank_areas(args.objective),
    }
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return
    print(f'{result["build"]} — objectif : {args.objective}')
    print(result["warning"])
    for i, area in enumerate(result["areas"], 1):
        print(f'{i:>2}. {area["name"]:<38} {area["score"]:>5.1f}/100  confiance {area["confidence"]:.0%}')
        print(f'    + {", ".join(area["reasons"])}')
        print(f'    ! {area["caution"]}')

if __name__ == "__main__":
    main()
