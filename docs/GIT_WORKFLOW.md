# Git contribution guide

## One-time setup (everyone)
```bash
git clone <repo-url>
cd retail-customer-churn
git config user.name "Your Name"
git config user.email "you@example.com"
```

## Create your branch (use your own name)
```bash
git checkout main && git pull origin main
git checkout -b feature/sony-segmentation
# bharath: feature/bharath-cleaning   laxmi: feature/laxmi-eda
# abhishek: feature/abhishek-integration   palvika: feature/palvika-ml   diya: feature/diya-dashboard
```

## Daily loop
```bash
git pull origin main                 # get latest team changes
# edit ONLY your own files
git status
git add src/segmentation.py
git commit -m "feat: implement RFM feature engineering"
git push -u origin feature/sony-segmentation
```
Commit messages: `feat:` new code, `docs:` documentation, `fix:` bug fix. Commit only work you actually did.

## Pull request
1. On GitHub open **Compare & pull request** from your branch into `main`.
2. Describe what changed and how to test it.
3. Abhishek reviews, requests changes if needed, then **Squash/Merge**.
4. After merge: `git checkout main && git pull origin main`.

## Rules
- Never commit `.env`, passwords, or `data/raw/Amazon.csv`.
- Do not edit another member's files; ask them or Abhishek.
- Resolve conflicts by `git pull origin main`, fixing marked files, then `git add` + `git commit`.
