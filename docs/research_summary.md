# Research summary

## Question
Does execution-guided self-correction improve local execution-result accuracy over a single schema-aware Gemini generation, and how does the additional intervention compare with lightweight semantic checks and a random re-ask?

## Design
The four paired conditions use one common initial SQL prediction per question. The baseline executes it without repair. Execution feedback can request at most two revisions when SQLite reports an error (excluding the row-limit condition). Checks augment that trigger with lexical heuristics for count, average, and extremum questions. Random re-ask regenerates once from the original prompt for a predeclared 50% probability based on a seeded per-index random draw. The random arm is not matched to the other arms by actual call budget. No reference query is supplied to Gemini.

The runner sends schema DDL and questions to the hosted model; database rows remain local. Queries execute with a single-SELECT validation, read-only URI, query-only mode, restricted SQLite authorizer, progress handler, and a 100,000-row cap. These measures are not a production security sandbox.

## Findings
The archived 100-question sample covers 18 databases. Baseline, execution feedback, and checks each achieved 79% local execution-result accuracy; random re-ask achieved 77%. All arms achieved 100% SQL validity. The execution-only arm had no natural invalid inputs to repair. Heuristic feedback generated eight additional successful responses on four questions, changing no correctness outcomes. Random re-ask generated 55 additional successful responses, correcting one originally incorrect answer while causing three previously correct answers to become incorrect. Its exact paired McNemar p-value was 0.625.

The findings do not establish equivalence and should not be reported as an improvement from self-correction. Rather, in this sample SQL validity was insufficient as a proxy for semantic accuracy. A broader semantic feedback mechanism is a plausible research direction, to be tested rather than assumed effective.

## Evaluation
Accuracy is the fraction of completed paired examples whose generated results match the reference result under the local comparison rule. It compares ordered tuples when the reference SQL contains an ORDER BY pattern, otherwise compares multisets of row tuples; duplicate counts and column positions are preserved. Finite floating-point cells are rounded to six decimal places. This is a diagnostic comparator rather than the official Spider scoring procedure. SQL validity means the bounded local execution completed without error. Wilson 95% intervals quantify descriptive binomial uncertainty; the exact McNemar tests compare discordant paired outcomes, without adjustment for multiple comparisons. The conventional output is 1 when there are no discordant pairs, not evidence for equivalence.

## Limitations
The study evaluates a 100-question development sample, not a held-out test benchmark. Results may be affected by question clustering within databases, model exposure to Spider during pretraining, API nondeterminism, the local comparator, and the absence of natural execution errors. Forty-three rate-limit events were logged and recovered; reported successful call counts do not count all API requests, discarded incomplete attempts, tokens, or dollar costs. Latency is historical in the recorded environment and may vary with service conditions. The natural repair rate is undefined because there were zero initially invalid predictions. The lexical heuristics are imperfect and may not detect semantic errors involving joins, aggregation, duplicates or output columns. No GPU was needed locally for hosted inference.

## Reproduction boundary
The published outcome log contains paired correctness, validity, successful call counts and timing only. It supports complete recalculation of the summary but not independent re-scoring of the original SQL. A live rerun with Spider and an API key is required for independent SQL generation and reference execution. Exact model output is not guaranteed.
