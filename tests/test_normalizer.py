import json

import pytest

from matcher.taxonomy.normalizer import TAXONOMY_PATH, extract_skills


def skills(text):
    return extract_skills(text)["canonical_skills"]


@pytest.mark.parametrize("text, expected", [
    ("C++", ["cpp"]),
    ("C#", ["csharp"]),
    (".NET", ["dotnet"]),
    ("ASP.NET Core", ["dotnet"]),
    ("Node.js", ["nodejs"]),
    ("CI/CD", ["ci-cd"]),
    ("(C++/C#), Node.js.", ["cpp", "csharp", "nodejs"]),
    ("I write Python.", ["python"]),
    ("Python-based APIs", ["python"]),
    ("scikit\u2011learn", ["scikit-learn"]),
    ("machine\nlearning", ["machine-learning"]),
    ("React Native", ["react-native"]),
    ("GitHub Actions", ["github-actions"]),
    ("Go, R, Rust", ["go", "r", "rust"]),
    ("golang", ["go"]),
])
def test_matches(text, expected):
    assert skills(text) == expected


@pytest.mark.parametrize("text", [
    "Google Sheets & good leadership",
    "Django",
    "ongoing cargo logistics",
    "I like to go hiking",
    "Go above and beyond",
    "Go-to-market strategy",
    "R&D department",
    "R. Khan",
    "I excel at helping the rest of the team express ideas",
    "visit example.net",
    "main.py",
])
def test_false_positive_traps(text):
    assert not {"go", "r", "excel", "rest-api", "express", "dotnet", "python"} & set(skills(text))


def test_react_does_not_match_r():
    assert skills("React") == ["react"]


def test_java_and_javascript_are_distinct():
    assert skills("JavaScript") == ["javascript"]


def test_resume_matches_job_description():
    resume = "NodeJS, Vue 3, C++, sklearn"
    job = "Node.js, Vue.js, C++, scikit-learn"
    assert skills(resume) == skills(job) == ["cpp", "nodejs", "scikit-learn", "vuejs"]


def test_duplicates_are_removed_and_raw_aliases_kept():
    result = extract_skills("sklearn, Scikit-Learn, sklearn")
    assert result == {
        "canonical_skills": ["scikit-learn"],
        "matched_aliases": ["Scikit-Learn", "sklearn"],
    }


@pytest.mark.parametrize("text", ["", "   \n\t", "!!! ???"])
def test_empty_text(text):
    assert extract_skills(text) == {"canonical_skills": [], "matched_aliases": []}


def test_non_string_raises():
    with pytest.raises(TypeError):
        extract_skills(None)


def test_taxonomy_size():
    data = json.loads(TAXONOMY_PATH.read_text(encoding="utf-8"))
    assert len(data) >= 60
    assert sum(map(len, data.values())) >= 80
