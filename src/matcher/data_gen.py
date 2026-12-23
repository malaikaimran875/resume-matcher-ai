"""Create fake (synthetic) candidates, jobs and application outcomes.

The same seed always gives byte-identical files.
Run:  python src/matcher/data_gen.py
"""
import json
import random
from datetime import datetime, timedelta
from pathlib import Path

DEFAULT_OUT = Path(__file__).resolve().parents[2] / "data" / "synthetic"

# Fixed dates: never use "now", or the output would change every day.
START = datetime(2026, 1, 1)
END = datetime(2026, 7, 1)  # 6 months later

CITIES = ["Karachi", "Lahore", "Islamabad", "Rawalpindi", "Faisalabad", "Peshawar"]

# Each skill lists the messy ways people write it.
SKILLS = {
    "Python": ["Python", "python ", "PYTHON", "Python3"],
    "Node.js": ["Node.js", "NodeJS", "node js", "Node"],
    "JavaScript": ["JavaScript", "javascript", "JS"],
    "React": ["React", "ReactJS", "react.js"],
    "SQL": ["SQL", "sql", " Sql"],
    "PostgreSQL": ["PostgreSQL", "Postgres", "postgresql"],
    "Machine Learning": ["Machine Learning", "ML", "machine-learning"],
    "FastAPI": ["FastAPI", "fastapi", "Fast API"],
    "Docker": ["Docker", "docker "],
    "AWS": ["AWS", "aws", "Amazon Web Services"],
    "Git": ["Git", "git", "GIT"],
    "Excel": ["Excel", "MS Excel", "excel"],
    "Java": ["Java", "java"],
    "Communication": ["Communication", "communication skills"],
}

TITLES = {
    "Backend Developer": ["Python", "Node.js", "SQL", "PostgreSQL", "FastAPI", "Docker", "Git"],
    "Frontend Developer": ["JavaScript", "React", "Node.js", "Git", "Communication"],
    "Data Analyst": ["SQL", "Excel", "Python", "Communication"],
    "ML Engineer": ["Python", "Machine Learning", "SQL", "Docker", "AWS", "FastAPI"],
    "DevOps Engineer": ["Docker", "AWS", "Git", "Python"],
    "Java Developer": ["Java", "SQL", "PostgreSQL", "Git", "Docker"],
}


def make_candidates(rng, n=300):
    candidates = []
    for i in range(1, n + 1):
        # Every 5th candidate is a fresh graduate with a sparse profile.
        fresh = i % 5 == 0
        years = 0 if fresh else rng.randint(1, 12)
        count = rng.randint(0, 2) if fresh else rng.randint(3, 7)
        chosen = rng.sample(list(SKILLS), count)
        raw = [rng.choice(SKILLS[s]) for s in chosen]
        city = rng.choice(CITIES)
        if fresh:
            text = f"Fresh graduate from {city}. Looking for a first job."
        else:
            text = f"Professional from {city} with {years} years of experience."
        if raw:
            text += " Skills: " + ", ".join(raw) + "."
        candidates.append({
            "candidate_id": f"C{i:04d}",
            "city": city,
            "years_exp": years,
            "raw_skills": raw,
            "resume_text": text,
        })
    return candidates


def random_time(rng, start, end):
    return start + timedelta(seconds=rng.randrange(int((end - start).total_seconds())))


def make_jobs(rng, n=60):
    jobs = []
    for i in range(1, n + 1):
        title = rng.choice(list(TITLES))
        pool = TITLES[title]
        picked = rng.sample(pool, rng.randint(3, len(pool)))
        # The first job is posted on day one so the data covers all 6 months.
        created = START if i == 1 else random_time(rng, START, END - timedelta(days=14))
        jobs.append({
            "job_id": f"J{i:03d}",
            "title": title,
            "required_skills": picked[:-1],
            "preferred_skills": picked[-1:],
            "created_at": created.isoformat(),
        })
    return jobs


def clean_skill(raw):
    """Turn a messy spelling back into the standard name (used for scoring only)."""
    for name, variants in SKILLS.items():
        if raw.strip().lower() in [v.strip().lower() for v in variants]:
            return name
    return raw


def make_outcomes(rng, candidates, jobs, n=1200):
    # sample() guarantees nobody applies to the same job twice.
    pairs = rng.sample([(c, j) for c in candidates for j in jobs], n)
    outcomes = []
    for c, j in pairs:
        have = {clean_skill(s) for s in c["raw_skills"]}
        need = j["required_skills"]
        match = len(have & set(need)) / len(need)
        bonus = 0.1 if have & set(j["preferred_skills"]) else 0.0
        # Better skill match = higher chance. City is deliberately ignored.
        chance = 0.05 + 0.65 * match + bonus + 0.01 * c["years_exp"]
        applied = random_time(rng, datetime.fromisoformat(j["created_at"]), END)
        outcomes.append({
            "candidate_id": c["candidate_id"],
            "job_id": j["job_id"],
            "applied_at": applied.isoformat(),
            "shortlisted": int(rng.random() < chance),
        })
    outcomes.sort(key=lambda o: (o["applied_at"], o["candidate_id"], o["job_id"]))
    return outcomes


def write_jsonl(path, rows):
    # newline="\n" keeps files identical on Windows, Mac and Linux.
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            f.write(json.dumps(row) + "\n")


def generate(out_dir=DEFAULT_OUT, seed=42):
    rng = random.Random(seed)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    candidates = make_candidates(rng)
    jobs = make_jobs(rng)
    outcomes = make_outcomes(rng, candidates, jobs)
    write_jsonl(out_dir / "candidates.jsonl", candidates)
    write_jsonl(out_dir / "jobs.jsonl", jobs)
    write_jsonl(out_dir / "outcomes.jsonl", outcomes)
    return candidates, jobs, outcomes


if __name__ == "__main__":
    c, j, o = generate()
    print(f"Created {len(c)} candidates, {len(j)} jobs, {len(o)} outcomes in {DEFAULT_OUT}")
