# Free Cross-Device Hosting via GitHub Pages (iOS / Android / WeChat Ready)

> **Why host on GitHub Pages instead of sending `.html` files directly?**
> On Android, you can open a local `.html` file in Edge/Chrome, **but iOS (WeChat / Files / Safari preview) sandboxes local HTML attachments**, breaking JavaScript buttons, `localStorage` progress, and relative links between `index.html` and chapter pages. Deploying the static `site_deploy_v1/` folder to **GitHub Pages** gives you a permanent HTTPS URL that opens cleanly in iOS Safari, Android browsers, and WeChat — **100% free, zero review queue, and zero server maintenance**.

---

## Option A: Zero-Terminal Web UI (Beginner Friendly, 3 Minutes)

1. Sign in to GitHub and click **New repository** (top-right `+`).
2. Name it something short and ASCII-only, e.g. `psych-review` or `anatomy-study`, set visibility to **Public** (free GitHub Pages requires Public on free plans), and click **Create repository**.
   - **Privacy tip**: only publish course notes you are comfortable sharing or own; avoid uploading copyrighted PDF slides or private student rosters — the built `site_deploy_v1/` contains only your summarized cards.
3. On the empty repo page, click **uploading an existing file** (or if the repo already has files, click **Add file → Upload files**).
4. Open your local `deploy/site_deploy_v1/` folder, select **everything inside it** (`index.html`, module `.html` files, and `assets/` if present), drag them into the browser upload box, and click **Commit changes**.
5. Go to repository **Settings → Pages** (left sidebar):
   - Under **Build and deployment → Source**, choose **Deploy from a branch**.
   - Under **Branch**, select `main` and `/ (root)`, then click **Save**.
6. Wait 1–2 minutes and refresh Settings → Pages. Your live HTTPS URL appears at the top:
   `https://<your-username>.github.io/<repo-name>/`

---

## Option B: One-Command CLI Deploy (With `gh` + `git`)

If you already have GitHub CLI (`gh`) signed in:

```bash
cd deploy/site_deploy_v1
git init -b main
git add .
git commit -m "Deploy study review site v1"
gh repo create <repo-name> --public --source=. --remote=origin --push
gh api -X POST "repos/$(gh api user -q .login)/<repo-name>/pages" \
  -f build_type=legacy \
  -f 'source[branch]=main' \
  -f 'source[path]=/'
```

When you later build `v2` (e.g. adding new chapters or fixing a typo), copy the updated files from `site_deploy_v2/` over your local repo folder and run:

```bash
git add -A && git commit -m "Update study site to v2" && git push
```

GitHub Pages automatically republishes within ~60 seconds. Your classmates' saved `localStorage` progress stays intact as long as `storage_key` (or `legacy_storage_keys`) matches!

---

## Mobile Full-Screen Shortcut Tip

- **iPhone (Safari)**: Open the live URL → tap **Share** (`↑`) → **Add to Home Screen**. The site launches full-screen like a native app with zero browser chrome.
- **Android (Edge / Chrome)**: Tap the top-right `⋮` menu → **Add to Home screen / Install app**.
- **WeChat**: Send the HTTPS URL directly in chat — works immediately inside WeChat's built-in browser and preserves `localStorage` progress per device.
