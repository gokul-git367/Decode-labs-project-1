# Explain folder – index

Read in this order:

| # | File | What it explains |
|---|------|------------------|
| 1 | `01_rubric_explained.md` | What a **rubric** is, and how this project scores against it |
| 2 | `02_big_picture.md` | The dataset, the goal, and the Input → Process → Output flow |
| 3 | `03_config_py.md` | `src/config.py` – settings |
| 4 | `04_pipeline_py_module1_input.md` | Loading, missing values, outliers |
| 5 | `05_pipeline_py_module2_process.md` | Feature engineering, one-hot, collinearity |
| 6 | `06_pipeline_py_module3_output.md` | Pandera contract |
| 7 | `07_run_pipeline_py.md` | The script that runs everything |
| 8 | `08_imputation_comparison_py.md` | Mean vs Median vs KNN experiment |
| 9 | `09_eda_plots_py.md` | The charts |
| 10 | `10_results_and_findings.md` | What the numbers actually showed |
| 11 | `11_github_and_linkedin.md` | Steps 3 & 4 of your task list |

How to run everything:
```bash
cd ~/Intern
source .venv/bin/activate          # (fish: source .venv/bin/activate.fish)
python src/run_pipeline.py
python src/imputation_comparison.py
python src/eda_plots.py
```
