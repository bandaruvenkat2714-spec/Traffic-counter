# City Traffic Flow Solver

## 1. Problem
Traffic counters cannot cover every road. Junction rules (cars in equal cars out) plus known counts should reveal the unmeasured flows.

## 2. Method
Each junction becomes a linear equation. The system is written as A·x = b. The ranks of A and [A | b] decide the outcome.

## 3. Three outcomes
- **One answer:** rank(A) equals the number of unknowns.
- **No answer:** rank(A) is less than rank([A | b]), so the counts contradict each other.
- **Many answers:** some unknowns are free. The program reports the number of free variables and the valid range.

## 4. Verification
- Substitute the solution into every junction equation and confirm the residuals are zero.
- Check that no flow is negative, including flows written as expressions of a free variable.

## 5. Results
Show the three cases from the test file and your own network, with each status and check.

## 6. Limits
- Exact counts are assumed. Noisy sensor data would need least squares.
- The feasible-range calculation handles one free variable. With more, the program reports only the count of free variables.

## 7. Future work
- Least-squares estimates for noisy counts.
- Recommending where to place new counters to reduce free variables.
