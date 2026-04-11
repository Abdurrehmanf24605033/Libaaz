# Easiest way to upload Libaaz to GitHub

## Which terminal to use

Use **any** of these (all work the same):

1. **Cursor / VS Code:** Press **Ctrl+`** (or **Cmd+`** on Mac) to open the terminal at the bottom, or use **Terminal → New Terminal**.
2. **Mac:** Open **Terminal** from Applications → Utilities (or press **Cmd+Space**, type **Terminal**, press Enter).

---

## Step 1: Create the repo on GitHub (one time)

1. Open in your browser: **https://github.com/new**
2. **Repository name:** type `Libaaz` (or any name you like)
3. Leave everything else as default. **Do not** tick "Add a README".
4. Click **Create repository**.

---

## Step 2: Run these commands in the terminal

Copy the block below, **replace YOUR_GITHUB_USERNAME** with your real GitHub username, then paste into the terminal and press Enter.

```bash
cd /Users/4star/Desktop/Libaaz
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/Libaaz.git
git push -u origin main
```

**Example:** If your username is `john123`, you’d run:

```bash
cd /Users/4star/Desktop/Libaaz
git remote add origin https://github.com/john123/Libaaz.git
git push -u origin main
```

---

## Step 3: When it asks for login

- **Username:** your GitHub username  
- **Password:** use a **Personal Access Token** (GitHub doesn’t accept your normal password here)

**To create a token:**

1. Go to **https://github.com/settings/tokens**
2. Click **Generate new token (classic)**
3. Name it (e.g. "Libaaz upload"), tick **repo**, then **Generate token**
4. Copy the token and paste it when the terminal asks for **Password**

---

## Done

Your project will be at:

**https://github.com/YOUR_GITHUB_USERNAME/Libaaz**

Replace `YOUR_GITHUB_USERNAME` with your username to open it.
