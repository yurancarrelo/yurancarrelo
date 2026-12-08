"""Collect the numbers shown on the profile and write azulejo/dados/dados.json.

Run from the repository root:  python3 azulejo/estatisticas.py
Then draw them with:           python3 azulejo/gerar.py

Nothing here is typed by hand. Every number is measured at the moment it runs:

- tests:  the three public repositories are cloned and their own test suites
          are run here; what is counted is the tests that passed.
- ci:     conclusion of the latest finished CI run on main of each repository
          (GitHub REST API; public data, a token only raises the rate limit).
- pulso:  the history that pulso publishes on its status page.

Standard library only. If any source fails, the script exits with an error and
leaves dados.json untouched, so the profile never shows a half-measured number.
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

OWNER = "yurancarrelo"
OUT = Path(__file__).parent / "dados" / "dados.json"
HISTORY_URL = f"https://{OWNER}.github.io/pulso/historico.json"
CHART_TARGET = "GitHub"

# repository -> (command, pattern whose first group is the number of tests that passed)
SUITES = {
    "pulso": (["python3", "-m", "unittest"], r"Ran (\d+) tests? in .*\n\nOK"),
    "cofre": (["bash", "tests/run.sh"], r"(\d+) passaram, 0 falharam"),
    "bancada": (["python3", "-m", "unittest"], r"Ran (\d+) tests? in .*\n\nOK"),
}


def fetch_json(url):
    request = urllib.request.Request(url, headers={"User-Agent": "azulejo-estatisticas"})
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        request.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def passing_tests(repo, folder):
    """Run the repository's own tests and return how many passed (fails loudly otherwise)."""
    command, pattern = SUITES[repo]
    # No credentials reach code that comes from another repository.
    env = {k: v for k, v in os.environ.items() if "TOKEN" not in k.upper()}
    run = subprocess.run(command, cwd=folder, capture_output=True, text=True, timeout=600, env=env)
    match = re.search(pattern, run.stdout + run.stderr)
    if run.returncode != 0 or not match:
        raise SystemExit(f"{repo}: the test suite did not pass cleanly (exit {run.returncode}).")
    return int(match.group(1))


def ci_conclusion(repo):
    data = fetch_json(f"https://api.github.com/repos/{OWNER}/{repo}/actions/workflows/ci.yml/runs"
                      "?branch=main&status=completed&per_page=1")
    runs = data.get("workflow_runs") or []
    if not runs:
        raise SystemExit(f"{repo}: no finished CI run found on main.")
    return runs[0]["conclusion"]


def pulso_numbers():
    rounds = fetch_json(HISTORY_URL)["medicoes"]
    if not rounds:
        raise SystemExit("pulso: the published history is empty.")
    samples = sum(t["amostras"] for r in rounds for t in r["alvos"].values())
    failures = sum(t["falhas"] for r in rounds for t in r["alvos"].values())
    series = [r["alvos"][CHART_TARGET]["mediana"] for r in rounds
              if r["alvos"].get(CHART_TARGET, {}).get("mediana") is not None]
    if len(series) < 2:
        raise SystemExit("pulso: not enough measurements to draw a chart.")
    return {"alvo": CHART_TARGET, "serie": series[-24:], "medicoes": len(rounds),
            "amostras": samples, "falhas": failures, "ultima": rounds[-1]["quando"]}


def collect(repos_dir):
    tests = {}
    with tempfile.TemporaryDirectory() as tmp:
        for repo in SUITES:
            folder = Path(repos_dir) / repo if repos_dir else Path(tmp) / repo
            if not repos_dir:
                subprocess.run(["git", "clone", "--quiet", "--depth", "1",
                                f"https://github.com/{OWNER}/{repo}.git", str(folder)], check=True, timeout=300)
            tests[repo] = passing_tests(repo, folder)
    return {
        "atualizado": datetime.datetime.now(datetime.timezone.utc).date().isoformat(),
        "testes": tests,
        "ci": {repo: ci_conclusion(repo) for repo in SUITES},
        "pulso": pulso_numbers(),
    }


def main():
    parser = argparse.ArgumentParser(description="Collect the numbers shown on the profile.")
    parser.add_argument("--repos", help="folder that already holds pulso/, cofre/ and bancada/ (skips the clone)")
    args = parser.parse_args()
    data = collect(args.repos)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    json.dump(data, sys.stdout, ensure_ascii=False, indent=1)
    print()


if __name__ == "__main__":
    main()
