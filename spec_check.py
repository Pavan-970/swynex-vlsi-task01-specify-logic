"""Check the written specification against CSV vectors. Standard library only."""
import csv, itertools, sys

INPUTS = ["reset", "enable", "input_a", "input_b"]
FIELDS = ["case_id"] + INPUTS + ["expected_output"]

def logic(reset, enable, a, b):
    return int((not reset) and enable and a and b)

def evaluate(row):
    """Return (status, detail). Missing or non-binary values are rejected, never filled in."""
    for f in FIELDS[1:]:
        v = (row.get(f) or "").strip()
        if v == "":
            return "REJECT", f"missing {f}"
        if v not in ("0", "1"):
            return "REJECT", f"{f}={v} is not 0 or 1"
    got = logic(*(int(row[f]) for f in INPUTS))
    exp = int(row["expected_output"])
    return ("PASS" if got == exp else "FAIL"), f"observed={got} expected={exp}"

def clocked(sequence):
    """Behavioural model: q updates only on a rising clock edge; q is unknown before the first."""
    q, clk, trace = "X", 0, []
    for new_clk, *inp in sequence:
        if clk == 0 and new_clk == 1:
            q = logic(*inp)
        clk = new_clk
        trace.append(q)
    return trace

def main():
    with open("practice-data.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    results = [(r["case_id"], *evaluate(r)) for r in rows]

    combos = {tuple(int(r[f]) for f in INPUTS) for r in rows}
    complete = len(rows) == 16 and combos == set(itertools.product((0, 1), repeat=4))

    with open("truth_table.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["case_id"] + INPUTS + ["expected_output", "q_next", "status"])
        for r, (_, status, _) in zip(rows, results):
            w.writerow([r[k] for k in FIELDS] + [logic(*(int(r[k]) for k in INPUTS)), status])

    print("PRACTICE VECTORS")
    for c, s, d in results:
        print(c, s, d)
    passed = sum(s == "PASS" for _, s, _ in results)
    print(f"{passed}/{len(rows)} passed; all 16 input combinations present once: {complete}")

    print("\nVALIDATION CASES (synthetic)")
    with open("validation-cases.csv", newline="") as f:
        cases = list(csv.DictReader(f))
    record, ok = [], True
    for c in cases:
        status, detail = evaluate(c)
        match = status == c["expected_status"]
        ok &= match
        record.append([c["case_id"], c["description"], c["expected_status"], status, detail,
                       "PASS" if match else "FAIL", "test-log.txt"])
        print(c["case_id"], f"expected={c['expected_status']} observed={status} ({detail})")

    # (clk, reset, enable, a, b)
    seq = [(0,0,1,1,1), (1,0,1,1,1), (0,1,1,1,1), (1,1,1,1,1), (0,0,1,1,1), (1,0,1,1,1), (1,0,0,1,1)]
    want = ["X", 1, 1, 0, 0, 1, 1]
    got = clocked(seq)
    ok &= got == want
    status = "PASS" if got == want else "FAIL"
    print(f"\nCLOCK/RESET SEQUENCE\nexpected={want}\nobserved={got}\n{status}")
    record.append(["V06", "Clock/reset sequence (behavioural model)", " ".join(map(str, want)),
                   " ".join(map(str, got)), "value after each step", status, "test-log.txt"])

    with open("validation-results.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["test_id", "description", "expected", "observed", "detail", "result", "evidence"])
        w.writerows(record)
    sys.exit(0 if ok and complete and passed == len(rows) else 1)

main()
