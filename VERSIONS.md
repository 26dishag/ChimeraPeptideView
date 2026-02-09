# ChimeraData versions

## Push to GitHub

1. Create a new repository on GitHub (github.com → New repository). Name it e.g. `ChimeraData`. Do **not** add a README or .gitignore (you already have them locally).
2. Add the remote and push (replace `YOUR_USERNAME` and `ChimeraData` if different):
   ```bash
   cd "/Users/dishagupta/Library/Mobile Documents/com~apple~CloudDocs/ChimeraData"
   git remote add origin https://github.com/YOUR_USERNAME/ChimeraData.git
   git branch -M main
   git push -u origin main
   ```
3. If GitHub asks for auth, use a personal access token (Settings → Developer settings → Personal access tokens) or SSH.

**Note:** If `FULL_DATASET.csv` is very large (e.g. over 100 MB), GitHub may reject the push. Then add `FULL_DATASET.csv` to `.gitignore`, run `git rm --cached FULL_DATASET.csv`, commit, and push again. Keep the CSV elsewhere (e.g. local backup or cloud storage).

---

## Version A

Saved so you can revert all files to this state later.

### Revert to Version A

**Restore all tracked files to Version A (keeps untracked files):**
```bash
cd "/Users/dishagupta/Library/Mobile Documents/com~apple~CloudDocs/ChimeraData"
git checkout version_A -- .
```

**Discard all local changes and match Version A exactly:**
```bash
git reset --hard version_A
```
Warning: this permanently removes any uncommitted changes.

**See what’s in Version A:**
```bash
git show version_A --stat
```
