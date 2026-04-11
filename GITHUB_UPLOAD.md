# Upload Libaaz to GitHub

Your project is committed and ready to push. Follow **one** of the options below.

---

## Option A: Create repo on GitHub website, then push (recommended)

### 1. Create a new repository on GitHub

1. Go to **https://github.com/new**
2. **Repository name:** e.g. `Libaaz` or `libaaz-store`
3. **Description:** (optional) e.g. "Django e-commerce store"
4. Choose **Public**
5. **Do not** check "Add a README" (you already have one)
6. Click **Create repository**

### 2. Push your project from your computer

In Terminal, run (replace `YOUR_USERNAME` and `YOUR_REPO_NAME` with your GitHub username and repo name):

```bash
cd /Users/4star/Desktop/Libaaz

git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
git branch -M main
git push -u origin main
```

**Example:** If your username is `johndoe` and repo name is `Libaaz`:

```bash
git remote add origin https://github.com/johndoe/Libaaz.git
git branch -M main
git push -u origin main
```

### 3. When GitHub asks for login

- **Username:** your GitHub username  
- **Password:** use a **Personal Access Token** (GitHub no longer accepts account password for git)
  - Create one: GitHub → **Settings** → **Developer settings** → **Personal access tokens** → **Tokens (classic)** → **Generate new token**
  - Give it a name, check **repo**, then generate and copy the token. Use this as the password when pushing.

---

## Option B: Using GitHub CLI (if installed)

If you have [GitHub CLI](https://cli.github.com/) and are logged in:

```bash
cd /Users/4star/Desktop/Libaaz
gh repo create Libaaz --private --source=. --push
```

Use `--public` instead of `--private` if you want a public repo.

---

## After pushing

Your project will be at:

**https://github.com/YOUR_USERNAME/YOUR_REPO_NAME**

(e.g. **https://github.com/johndoe/Libaaz**)
