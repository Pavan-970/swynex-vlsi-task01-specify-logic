# Task 01: Specify logic

All data is synthetic practice data.

## Specification
`q_next = (NOT reset) AND enable AND input_a AND input_b`

## Clock and reset assumptions
The supplied data has no clock and does not define timing or polarity. These are design choices:

1. One clock, `clk`. The registered output `q` updates on the rising edge only.
2. `reset` is synchronous and active-high. It has priority over all other inputs.
3. `enable` is active-high. When it is 0, `q` becomes 0 at the next edge (it does not hold).
4. `q` is unknown at power-up until the first rising edge. Apply `reset=1` across one edge to initialise.
5. Inputs are synchronous to `clk` and meet setup and hold times.

## Truth table
X means "either value".

| reset | enable | input_a | input_b | q_next |
|---|---|---|---|---|
| 1 | X | X | X | 0 |
| 0 | 0 | X | X | 0 |
| 0 | 1 | 0 | X | 0 |
| 0 | 1 | 1 | 0 | 0 |
| 0 | 1 | 1 | 1 | 1 |

The full 16-row table is in `truth_table.csv`.

## Input rules
Fields are unitless bits (0 or 1); `case_id` is text. Missing or other values are rejected, not replaced.

## Workflow (original to output)
`practice-data.csv` (unchanged copy) -> `spec_check.py` -> `truth_table.csv`
(adds `q_next` and `status`) and `validation-results.csv`.

## Reproduce
Python 3, no extra packages. From the repository folder:

    python3 spec_check.py > test-log.txt

Exit code 0 means every check matched.

## Validation
V01 to V05 are in `validation-cases.csv`; V06 checks clock/reset behaviour.
For V05, the expected result is that the checker reports FAIL, showing it catches a wrong output.

## Limitations
- No HDL was written or simulated, and nothing was synthesised. The checks run a Python behavioural model.
- Setup/hold times, clock frequency and metastability are not analysed.
- `validation-template.csv` (named in the learning guide) was not supplied, so the results file uses its own columns.
