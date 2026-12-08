import json
from pathlib import Path

import numpy as np

from embeddings import similarity

DATA = Path(__file__).parent / "data"

COMPETENCIES = json.loads((DATA / "competencies.json").read_text(encoding="utf-8"))
COURSES = json.loads((DATA / "courses.json").read_text(encoding="utf-8"))

COMP_BY_ID = {c["id"]: c for c in COMPETENCIES["competencies"]}
ROLE_BY_ID = {r["id"]: r for r in COMPETENCIES["roles"]}


def find_gaps(role_id, scores):
    role = ROLE_BY_ID.get(role_id)
    if role is None:
        raise KeyError(role_id)
    gaps = []
    for comp_id, target in role["targets"].items():
        current = float(scores.get(comp_id, 0))
        current = max(0.0, min(5.0, current))
        gap = target - current
        comp = COMP_BY_ID[comp_id]
        gaps.append({
            "id": comp_id,
            "name": comp["name"],
            "current": current,
            "target": target,
            "gap": round(gap, 2),
        })
    gaps.sort(key=lambda g: g["gap"], reverse=True)
    return gaps


def recommend_courses(gaps, per_gap=2, min_gap=0.5):
    open_gaps = [g for g in gaps if g["gap"] >= min_gap]
    if not open_gaps:
        return []
    queries = [COMP_BY_ID[g["id"]]["name"] + ". " + COMP_BY_ID[g["id"]]["description"] for g in open_gaps]
    documents = [c["title"] + ". " + c["description"] for c in COURSES]
    sims = similarity(queries, documents)
    results = []
    for row, gap in zip(sims, open_gaps):
        order = np.argsort(-row)[:per_gap]
        results.append({
            "competency": gap["name"],
            "gap": gap["gap"],
            "courses": [
                {
                    "id": COURSES[i]["id"],
                    "title": COURSES[i]["title"],
                    "description": COURSES[i]["description"],
                    "hours": COURSES[i]["hours"],
                    "match": round(float(row[i]), 3),
                }
                for i in order
            ],
        })
    return results


def learning_plan(recommendations):
    seen = {}
    for rec in recommendations:
        for course in rec["courses"]:
            entry = seen.setdefault(course["id"], {**course, "covers": []})
            entry["covers"].append(rec["competency"])
    plan = sorted(seen.values(), key=lambda c: (-len(c["covers"]), -c["match"]))
    return {"courses": plan, "total_hours": sum(c["hours"] for c in plan)}
