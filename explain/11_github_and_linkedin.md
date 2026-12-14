# Tasks 3 & 4 – GitHub and LinkedIn

I have **not** pushed or posted anything: those are public actions under your name, so you do them (or tell me to).

## GitHub
```bash
cd ~/Intern
git init
git add .
git commit -m "Project 1: Advanced EDA & Feature Engineering"
# create an empty PUBLIC repo on github.com first, then:
git remote add origin https://github.com/<your-username>/<repo>.git
git branch -M main
git push -u origin main
```
`.gitignore` already excludes `.venv/`. The raw CSV and outputs are included so reviewers can see results.

## LinkedIn post – draft (edit it into your own words)
> Finished Project 1 of my Data Science internship at DecodeLabs: Advanced EDA & Feature Engineering.
> • Built a vectorised Pandas/NumPy pipeline on 1,200 e-commerce orders
> • Missing data via a decision matrix; IQR winsorization capped 8 outliers
> • Engineered 9 features; removed collinear pairs (>0.80 correlation)
> • Pandera validation of the output; KNN vs mean imputation experiment (KNN cut error ~10x on UnitPrice, with a caveat I explain in the repo)
> Code: <your GitHub link>
> Biggest lesson: ...
