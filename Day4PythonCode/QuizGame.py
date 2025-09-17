import csv
import os
import random
import time
from datetime import datetime


QUESTION_BANK = [
    {
        "q": "What is the capital of India?",
        "options": ["Mumbai", "New Delhi", "Kolkata", "Chennai"],
        "answer": 1
    },
    {
        "q": "Which data type is immutable in Python?",
        "options": ["List", "Dictionary", "Set", "Tuple"],
        "answer": 3
    },
    {
        "q": "What does CPU stand for?",
        "options": ["Central Process Unit", "Central Processing Unit", "Computer Processing Unit", "Control Processing Unit"],
        "answer": 1
    },
    {
        "q": "Which keyword defines a function in Python?",
        "options": ["func", "def", "function", "lambda"],
        "answer": 1
    },
    {
        "q": "Which is not a Python loop?",
        "options": ["for", "while", "loop", "nested for"],
        "answer": 2
    },
    {
        "q": "What is the output of len('hello'))?",
        "options": ["4", "5", "6", "Error"],
        "answer": 1
    },
    {
        "q": "Which library is used for data analysis in Python?",
        "options": ["numpy", "pandas", "matplotlib", "requests"],
        "answer": 1
    },
    {
        "q": "In Python, lists are enclosed in:",
        "options": ["{}", "[]", "()", "<>"],
        "answer": 1
    },
    {
        "q": "HTTP status 404 means:",
        "options": ["OK", "Forbidden", "Not Found", "Server Error"],
        "answer": 2
    },
    {
        "q": "What is 7 * 6?",
        "options": ["36", "40", "42", "48"],
        "answer": 2
    },
    {
        "q": "Which version control system is most common?",
        "options": ["Git", "SVN", "Mercurial", "Perforce"],
        "answer": 0
    },
    {
        "q": "What does RAM stand for?",
        "options": ["Random Access Memory", "Readily Available Memory", "Ready Access Memory", "Random Allocation Memory"],
        "answer": 0
    },
    {
        "q": "Which keyword handles exceptions in Python?",
        "options": ["catch", "except", "error", "rescue"],
        "answer": 1
    },
    {
        "q": "Which file format is best for tabular data interchange?",
        "options": ["TXT", "CSV", "JSON", "XML"],
        "answer": 1
    },
    {
        "q": "Which method adds an item to the end of a list?",
        "options": ["add()", "insert()", "append()", "push()"],
        "answer": 2
    },
]

RESULTS_FILE = "quiz_results.csv"

def ask_question(qobj, qnum, total):
    """Ask a single question; returns True if correct, else False."""
    question = qobj["q"]
    options = qobj["options"][:]
    correct_index = qobj["answer"]

    # Shuffle options but remember where the correct one went
    indices = list(range(len(options)))
    random.shuffle(indices)
    shuffled_options = [options[i] for i in indices]
    new_correct_index = indices.index(correct_index)

    print(f"\nQ{qnum}/{total}: {question}")
    labels = ["A", "B", "C", "D", "E", "F"]
    for i, opt in enumerate(shuffled_options):
        print(f"  {labels[i]}. {opt}")

    # Read user input safely
    while True:
        raw = input("Your answer (A/B/C/… or 1/2/3/…; S to skip): ").strip().upper()
        if raw in ("S", "SKIP"):
            print("Skipped.")
            return False, True  # (correct?, skipped?)
        # support numeric answers
        if raw.isdigit():
            idx = int(raw) - 1
        else:
            if raw in labels:
                idx = labels.index(raw)
            else:
                print("Invalid input. Try again.")
                continue
        if 0 <= idx < len(shuffled_options):
            break
        print("Choice out of range. Try again.")

    if idx == new_correct_index:
        print("✅ Correct!")
        return True, False
    else:
        print(f"❌ Incorrect. Correct answer: {labels[new_correct_index]}. {shuffled_options[new_correct_index]}")
        return False, False

def save_result(name, score, total, duration_sec):
    """Append the result to RESULTS_FILE (CSV)."""
    file_exists = os.path.exists(RESULTS_FILE)
    percent = round(100 * score / total, 2) if total else 0.0
    row = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "player": name,
        "score": score,
        "total": total,
        "percent": percent,
        "duration_sec": round(duration_sec, 2),
    }
    fieldnames = list(row.keys())
    with open(RESULTS_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)
    return row

def show_leaderboard(top_n=5):
    """Lightweight leaderboard from CSV (no pandas needed)."""
    if not os.path.exists(RESULTS_FILE):
        print("\nNo results yet. Be the first to play!")
        return
    rows = []
    with open(RESULTS_FILE, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            try:
                rows.append({
                    "timestamp": r["timestamp"],
                    "player": r["player"],
                    "score": int(r["score"]),
                    "total": int(r["total"]),
                    "percent": float(r["percent"]),
                    "duration_sec": float(r.get("duration_sec", 0)),
                })
            except (ValueError, KeyError):
                continue
    # Sort by percent desc, then duration asc, then timestamp desc
    rows.sort(key=lambda r: (-r["percent"], r["duration_sec"], r["timestamp"]), reverse=False)
    print(f"\n🏆 Leaderboard (Top {min(top_n, len(rows))}):")
    print("-" * 50)
    for i, r in enumerate(rows[:top_n], start=1):
        print(f"{i:>2}. {r['player']:<15} {r['percent']:>6.2f}%  ({r['score']}/{r['total']})  {r['duration_sec']}s  {r['timestamp']}")
    print("-" * 50)

def main():
    print("===== Quiz Game =====")
    player = input("Enter your name: ").strip() or "Player"
    try:
        total_q = int(input(f"How many questions? (1–{len(QUESTION_BANK)}): ").strip())
    except ValueError:
        total_q = min(5, len(QUESTION_BANK))
    total_q = max(1, min(total_q, len(QUESTION_BANK)))

    selected = random.sample(QUESTION_BANK, total_q)

    print("\nInstructions:")
    print("• Answer by typing A/B/C/... or 1/2/3/...")
    print("• Type S to skip a question.")
    print("• No negative marking.\n")

    start = time.time()
    score = 0
    skipped = 0
    for i, q in enumerate(selected, start=1):
        correct, was_skipped = ask_question(q, i, total_q)
        if was_skipped:
            skipped += 1
        elif correct:
            score += 1
        # tiny pause for readability
        time.sleep(0.2)
    duration = time.time() - start

    percent = round(100 * score / total_q, 2)
    print("\n===== Results =====")
    print(f"Player: {player}")
    print(f"Score : {score}/{total_q}  ({percent}%)")
    print(f"Skipped: {skipped}")
    print(f"Time  : {round(duration,2)} seconds")

    saved = save_result(player, score, total_q, duration)
    print(f"\nResult saved to {RESULTS_FILE} ✅")

    show_leaderboard(top_n=5)

if __name__ == "__main__":
    main()