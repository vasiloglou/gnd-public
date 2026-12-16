# C4 refactoring review

Keep the timing runner outside the runtime package. The runner reuses the public preparation call, real relation calculators and model dependency reader. It generates its own answers from the source rows so a common evaluator error cannot validate itself. A shared projection helper now applies the same ordered row budget to both full paths. The installed example uses only the public API.

A single-question model needs the whole asserted vocabulary for validation, but only its question's derived prerequisites. Compiling that closure prevents unrelated recursive work from inflating the cold time. The timings distinguish full-path residual overhead from explicit snapshot close. The two label sets describe different latency samples. No additional production refactor is needed.
