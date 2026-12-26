"""Mesure la précision de l'assistant.

python -m evals.run_evals            jeu de travail (evals/cases.py)
python -m evals.run_evals holdout    jeu caché (evals/holdout.py)
python -m evals.run_evals refs       réponses de référence du jeu caché, sans appeler le modèle
"""

import sys
from collections import defaultdict
from pathlib import Path

from evals.cases import CASES
from evals.compare import same_result
from evals.holdout import HOLDOUT
from generate_sql import CannotAnswer, generate_sql
from run_query import run_query

RUNS = 3
LOG_DIR = Path("logs")


def reference_results(case: dict) -> list[list[tuple]]:
    """Les résultats acceptés pour une question (aucun si on attend un refus)."""
    queries = [case[key] for key in ("sql", "alternative_sql") if key in case]
    return [run_query(sql)[1] for sql in queries]


def check_case(case: dict, references: list[list[tuple]]) -> tuple[bool, str]:
    """Pose la question au modèle. Renvoie le verdict et ce qu'il a répondu."""
    expects_refusal = case.get("refusal", False)
    sql = ""
    try:
        sql = generate_sql(case["question"])
        _, rows = run_query(sql)
    except CannotAnswer as refusal:
        return expects_refusal, f"REFUS : {refusal}"
    except Exception as exc:
        return False, f"{sql}\nERREUR : {exc}"
    if expects_refusal:
        return False, f"{sql}\n(un refus était attendu)"
    decimals = case.get("decimals", 1)
    return any(same_result(ref, rows, decimals) for ref in references), sql


def run(cases: list[dict]) -> list[str]:
    """Pose toutes les questions et renvoie les lignes du rapport."""
    lines = []
    total = 0
    by_difficulty = defaultdict(lambda: [0, 0])  # difficulté -> [réussites, essais]

    def report(line: str) -> None:
        print(line, flush=True)
        lines.append(line)

    for case in cases:
        references = reference_results(case)
        results = [check_case(case, references) for _ in range(RUNS)]
        passed = sum(ok for ok, _ in results)
        total += passed
        by_difficulty[case["difficulty"]][0] += passed
        by_difficulty[case["difficulty"]][1] += RUNS
        report(f"{case['id']:>2}. {passed}/{RUNS} [{case['difficulty']}] {case['question']}")
        for ok, response in results:
            if not ok:
                report(f"    {response}\n")

    for difficulty, (passed, tried) in by_difficulty.items():
        report(f"{difficulty:<10} {passed}/{tried} = {100 * passed / tried:.0f} %")
    attempts = len(cases) * RUNS
    report(f"Score : {total}/{attempts} = {100 * total / attempts:.0f} %")
    return lines


def show_references(cases: list[dict]) -> list[str]:
    lines = [
        f"{case['id']:>2}. {case['question']}\n    {reference_results(case) or 'refus attendu'}"
        for case in cases
    ]
    print("\n".join(lines))
    return lines


def main() -> None:
    mode = sys.argv[1] if len(sys.argv) > 1 else "cases"
    if mode == "cases":
        lines = run(CASES)
    elif mode == "holdout":
        lines = run(HOLDOUT)
    elif mode == "refs":
        lines = show_references(HOLDOUT)
    else:
        sys.exit("Modes possibles : cases, holdout, refs")
    LOG_DIR.mkdir(exist_ok=True)
    (LOG_DIR / f"evals_{mode}.txt").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
