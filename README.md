# Caffeinated Frames

Your photography portfolio, hosted free on GitHub Pages. It holds all 380 photos from your 259 Instagram posts (every photo in your carousels included): 40 featured shots in five curated series, then the other 340 in posting order under "From the Feed". It doesn't depend on Claude or any other service. Anyone with the link can view it, no sign-in needed.

When it's live, your site will be at:

- **Portfolio:** `https://YOUR-USERNAME.github.io/caffeinated-frames/`
- **Studio (your photo editor):** `https://YOUR-USERNAME.github.io/caffeinated-frames/studio/`

---

## One-time setup (about 15 minutes, easiest on your laptop)

1. **Create a free GitHub account** at github.com, if you don't have one.
2. **Create a repository.** Tap **+** → **New repository**.
   - Name: `caffeinated-frames`
   - Visibility: **Public** (free GitHub Pages needs this)
   - Tap **Create repository**.
3. **Upload the site files with GitHub Desktop.** There are 380 photos, and GitHub's website only accepts 100 files per upload, so use the free desktop app for this first upload:
   1. Install **GitHub Desktop** from desktop.github.com and sign in.
   2. On your new repository's page, click **Code** → **Open with GitHub Desktop**, then click **Clone**. This creates an empty `caffeinated-frames` folder on your laptop, usually in `Documents\GitHub`.
   3. Unzip `caffeinated-frames.zip`. Copy **everything inside** the unzipped `caffeinated-frames` folder into that empty folder. That includes `photos`, `scripts`, `templates`, `.github`, `README.md`, `site.json`, `series.json` and `.gitignore`.
   4. Back in GitHub Desktop, type a summary like "Add portfolio", click **Commit to main**, then click **Push origin**.
   - Windows hides folders that start with a dot. If `.github` doesn't copy across, see **If the site doesn't appear** below.

   After this, everyday additions work from your phone's browser (see below). You only need GitHub Desktop again if you add lots of photos at once.
4. **Turn on Pages.** Go to **Settings** → **Pages**. Under **Build and deployment** → **Source**, choose **GitHub Actions**.
5. **Wait about 2 minutes.** Open the **Actions** tab: when "Publish site" shows a green tick, your site is live at the address above.
6. **Connect the Studio to your repository.** In the repository, open `site.json` → tap the pencil icon → fill in:
   ```json
   "site_url": "https://YOUR-USERNAME.github.io/caffeinated-frames",
   "github_repo": "YOUR-USERNAME/caffeinated-frames",
   ```
   Then click **Commit changes**. This gives the Studio one-tap upload links, and makes shared links show your keeper photo as a preview.

---

## Adding a photo (from your phone)

1. Open your **Studio** link. Bookmark it, since it isn't linked from the public site.
2. **Choose a photo**, then edit it:
   - **Looks:** Original, Mono, Noir, Silver, Golden, Faded
   - **Crop:** 1:1, 4:5, 3:2, 16:9, 9:16 or original, plus zoom and drag to frame
   - **Rotate and flip**
   - **Tone:** exposure, contrast, saturation, warmth, fade, vignette, grain
   - **Hold to see original** compares your edit with the unedited photo.
3. Add a **title**, plus place, caption, series and month if you like.
4. Tap **Download edited photo**. The title and caption are saved inside the file.
5. Tap **Open upload page**, choose the downloaded file, then tap **Commit changes**.
6. About a minute later, it's on your site.

**New series:** pick "＋ New series…" in the Studio and name it. Before uploading, the Studio shows an extra **Create folder** step. Do that first.

---

## Managing your site

| To… | Do this on GitHub |
|---|---|
| Remove a photo | Open it in `photos/<series>/` → **…** menu → **Delete file** → Commit |
| Reorder photos in a series | Photos sort by file name. Rename files (`01-…`, `02-…`) to change the order |
| Rename a series or add its description | Edit `series.json` |
| Fix a title or caption in the "From the Feed" sections | Edit `_captions.json` inside that series' folder. Titles came from your Instagram captions; posts with only hashtags are "Untitled" |
| Hide a series from the top menu | Add `"nav": false` to it in `series.json` (the Feed sections share one "Archive" link) |
| Reorder series | Change the order in `series.json`, or rename folders (`01-…`, `02-…`) |
| Change the contact-sheet photos or the circled keeper | Edit `hero`, `keeper` and `keeper_label` in `site.json` |
| Change the site name or your handle | Edit `title` and `handle` in `site.json` |
| Change the headline, intro or About text | Edit `templates/index.html` |

Every change you commit republishes the site automatically.

## Uploading without the Studio

You can upload any JPG, PNG or WebP straight into a `photos/<series>/` folder. The title then comes from the file name (`kala-ghoda-sunday.jpg` → "Kala ghoda sunday"), and the date from the camera.

**Privacy note:** photos straight from your phone may contain your GPS location. The website itself never shows it, because the site strips that data. But the original file sits in your public repository, where anyone can download it. Photos saved from the Studio contain no location, so it's the safer route.

## Your own domain (optional)

Bought something like `caffeinatedframes.com`? Go to **Settings** → **Pages** → **Custom domain** and follow GitHub's instructions. Then update `site_url` in `site.json`.

## If the site doesn't appear

- **Actions tab shows nothing:** the `.github` folder didn't upload. Go to **Add file** → **Create new file**, type `.github/workflows/deploy.yml` as the name, paste in the contents of that file from the zip, and commit.
- **Red cross in Actions:** open it to read the error. Re-run it from the **Actions** tab.
- **404 page:** make sure Settings → Pages → Source is set to **GitHub Actions**.

## How it works

`scripts/build.py` reads the `photos/` folders, makes web-sized images, and writes the site into `_site/`. `.github/workflows/deploy.yml` runs it on every commit and publishes the result. To preview on a computer, run `pip install pillow`, then `python scripts/build.py`, then open `_site/index.html`.
