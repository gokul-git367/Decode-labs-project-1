# `src/config.py`

A settings file: change a number **here** and every script follows.

```python
ROOT = Path(__file__).resolve().parents[1]
```
`__file__` = this file's path; `.parents[1]` goes up two levels to `~/Intern`. So paths work from anywhere.

```python
RAW_CSV, OUT_DIR, FIG_DIR, DATA_DIR
```
Where the input CSV and the output folders live.

```python
DROP_BELOW = 0.05     # <5 %  drop rows
IMPUTE_BELOW = 0.20   # 5–20 % impute; >20 % KNN
```
The **Missing Data Decision Matrix** thresholds from the slides.

`IQR_MULTIPLIER = 1.5` – the classic whisker length. `CORR_THRESHOLD = 0.80` – above this two features are "too similar".

`TARGET = "TotalPrice"` – the column a future model would predict; also used to decide which collinear feature to drop.

`NUMERIC_COLS / CATEGORICAL_COLS / ID_COLS` – column groups. `RANDOM_STATE = 42` – fixed seed so results repeat.
