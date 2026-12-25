from evals.cases import CASES
from evals.compare import same_result
from generate_sql import generate_sql
from run_query import run_query

RUNS = 3


def check_case(case: dict, expected_rows: list[tuple]) -> tuple[bool, str]:
    """Pose la question au modèle. Renvoie le verdict et le SQL généré (ou l'erreur)."""
    sql = ""
    try:
        sql = generate_sql(case["question"])
        _, actual_rows = run_query(sql)
    except Exception as exc:
        return False, f"{sql}\nERREUR : {exc}"
    return same_result(expected_rows, actual_rows), sql


def main() -> None:
    total = 0
    for case in CASES:
        _, expected_rows = run_query(case["sql"])
        passed = 0
        failed_sql = None
        for _ in range(RUNS):
            ok, sql = check_case(case, expected_rows)
            if ok:
                passed += 1
            else:
                failed_sql = sql
        total += passed
        print(f"{case['id']:>2}. {passed}/{RUNS} [{case['difficulty']}] {case['question']}")
        if failed_sql:
            print(f"    {failed_sql}\n")

    attempts = len(CASES) * RUNS
    print(f"Score : {total}/{attempts} = {100 * total / attempts:.0f} %")


if __name__ == "__main__":
    main()