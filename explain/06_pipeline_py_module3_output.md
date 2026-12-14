# `src/pipeline.py` – Module 3: OUTPUT (contracts)

## `validate_schema(df)`
A **Pandera schema** is a written contract for the data: "OrderID must be unique text,
Quantity between 1 and 5, UnitPrice > 0, is_weekend only 0 or 1 …".

* `pa.Column(type, checks, coerce=True)` – expected type and rules (`coerce` converts e.g. int32→int64 safely).
* `strict=False` – extra columns are allowed.
* `schema.validate(df, lazy=True)` – **lazy** means it checks *everything* and reports *all* failures together
  in `failure_cases`, instead of crashing on the first bad value.
* Returns `(True, None)` when the data passes, else `(False, failure_table)`.

Why it matters: silent data corruption is the enemy of production ML; the contract fails loudly.

## Feast (not implemented)
The slides also describe the Feast feature store (offline/online stores, point-in-time joins).
It needs infrastructure beyond an internship exercise, so I did not fake it. The output file keeps
`OrderID` (entity) and `Date` (event timestamp), which are exactly what Feast needs later.
