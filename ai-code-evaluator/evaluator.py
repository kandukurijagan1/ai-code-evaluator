import ast
import subprocess
import tempfile
import textwrap
import time
import os
import sys

TEST_CASES = [
    ("abc", 3),
    ("aaa", 1),
    ("", 0),
    ("ababa", 3),
]

def analyze_readability(code: str):
    issues = []
    score = 100

    if '"""' not in code and "'''" not in code:
        issues.append("Add a docstring to explain the function purpose.")
        score -= 15

    if "#" not in code:
        issues.append("Add inline comments to explain key logic.")
        score -= 10

    bad_names = ["x", "y", "a", "b", "temp", "tmp"]
    for name in bad_names:
        if f"{name} =" in code:
            issues.append(f"Rename variable '{name}' to something meaningful.")
            score -= 5

    if len(code.splitlines()) > 80:
        issues.append("Function is long. Consider breaking into smaller functions.")
        score -= 5

    return max(score, 0), issues


def estimate_complexity(code: str):
    loop_count = code.count("for") + code.count("while")
    if loop_count >= 2:
        return "O(n²)", 60, "Nested loops detected. Try reducing to single pass."
    elif loop_count == 1:
        return "O(n)", 85, "Single loop detected. Good efficiency."
    else:
        return "O(1)", 95, "No loops detected. Very efficient."


def run_test_cases(code: str):
    try:
        tree = ast.parse(code)
    except Exception as e:
        return 0, [f"Syntax Error: {e}"]

    if "def solution" not in code:
        return 0, ["Function 'solution(input)' not found."]

    feedback = []
    passed = 0

    safe_wrapper = textwrap.dedent("""
    import sys

    def _run(inp):
        return solution(inp)

    if __name__ == "__main__":
        data = sys.stdin.read()
        try:
            out = _run(data.strip())
            print(out)
        except Exception as e:
            print("ERROR:", e)
    """)

    with tempfile.NamedTemporaryFile(delete=False, suffix=".py", mode="w", encoding="utf-8") as f:
        f.write(code + "\n" + safe_wrapper)
        temp_file = f.name

    for inp, expected in TEST_CASES:
        try:
            proc = subprocess.run(
                [sys.executable, temp_file],
                input=inp,
                text=True,
                capture_output=True,
                timeout=2
            )
            output = proc.stdout.strip()

            if output == str(expected):
                passed += 1
            else:
                feedback.append(f"Input '{inp}': expected {expected}, got {output}")
        except subprocess.TimeoutExpired:
            feedback.append(f"Timeout on input '{inp}' (possible infinite loop)")
        except Exception as e:
            feedback.append(f"Runtime error on input '{inp}': {e}")

    os.remove(temp_file)
    score = int((passed / len(TEST_CASES)) * 100)
    return score, feedback


def evaluate_code(code: str):
    correctness, test_feedback = run_test_cases(code)
    complexity, efficiency, eff_feedback = estimate_complexity(code)
    readability, read_feedback = analyze_readability(code)

    overall = int(
        correctness * 0.5 +
        efficiency * 0.3 +
        readability * 0.2
    )

    return {
        "overall": overall,
        "correctness": correctness,
        "complexity": complexity,
        "efficiency": efficiency,
        "eff_feedback": eff_feedback,
        "readability": readability,
        "read_feedback": read_feedback,
        "test_feedback": test_feedback
    }
