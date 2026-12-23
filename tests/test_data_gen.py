from matcher.data_gen import generate

FILES = ["candidates.jsonl", "jobs.jsonl", "outcomes.jsonl"]


def test_same_seed_gives_identical_bytes(tmp_path):
    generate(tmp_path / "a", seed=42)
    generate(tmp_path / "b", seed=42)
    for name in FILES:
        assert (tmp_path / "a" / name).read_bytes() == (tmp_path / "b" / name).read_bytes()


def test_counts_and_links(tmp_path):
    candidates, jobs, outcomes = generate(tmp_path)
    assert (len(candidates), len(jobs), len(outcomes)) == (300, 60, 1200)
    candidate_ids = {c["candidate_id"] for c in candidates}
    created = {j["job_id"]: j["created_at"] for j in jobs}
    for o in outcomes:
        assert o["candidate_id"] in candidate_ids
        assert o["applied_at"] >= created[o["job_id"]]
        assert o["shortlisted"] in (0, 1)
    assert {o["applied_at"][:7] for o in outcomes} == {f"2026-0{m}" for m in range(1, 7)}
