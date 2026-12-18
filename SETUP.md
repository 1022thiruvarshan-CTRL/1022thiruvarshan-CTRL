# THIRU — setup & customization

This folder is a complete GitHub Profile README package for
[**1022thiruvarshan-CTRL**](https://github.com/1022thiruvarshan-CTRL): the
README, every visual asset, a self-hosted GitHub stats card, a contribution
snake, and the two GitHub Actions workflows that keep them fresh.

The design is deliberately **dark-only**. It uses deep charcoal, violet, blue,
and grey, with restrained animation. No third-party statistics-image service is
required for the core dashboard.

---

## Quick start

1. Create (or open) the special profile repository named exactly
   `1022thiruvarshan-CTRL`.
2. In **Settings → Actions → General**, allow the workflows and set
   **Workflow permissions** to **Read and write**.
3. Upload everything in this folder — including `assets/`, `data/`, `scripts/`,
   and `.github/` — to the repository.
4. Open the **Actions** tab and run **Generate Contribution Snake** once, then
   **Refresh GitHub Signal** once.
5. Reload your profile. If images look stale, hard-refresh the page.

That is the whole launch. Everything else below explains the details and how to
change the content.

---

## What is in this package

```text
README.md                          the profile README
SETUP.md                           this guide
.gitignore                         keeps local cache files out of the repo
assets/
  banner.jpg                       custom graffiti hero
  bio.svg                          custom bio card (text + 2 animated stickers)
  divider.svg                      section divider
  github-signal.svg                generated stats dashboard (committed)
  project-vault.svg                featured-projects empty state
  snake.svg                        fallback; replaced by the Snake Action
  stack/                           local technology icons + sources
data/
  github_snapshot.json             last verified public GitHub data
scripts/
  update_stats.py                  stats generator (Python standard library)
.github/
  workflows/
    update-stats.yml               refreshes the dashboard daily
    snake.yml                      regenerates the contribution snake daily
```

### Real data vs. intentional empty states

The README does **not** invent projects, social accounts, email addresses,
experience, education, or achievements.

At the time this package was generated, the public profile had:

- 0 public repositories
- 0 followers, 0 following
- 1 contribution, on 1 active day

Those facts are shown honestly. The featured-projects panel is an empty state,
and the language index says it is waiting for the first project.

Publishing this package creates the special profile repository itself. That
repository is infrastructure, not a featured project, so:

- the **public repositories** counter will become `1`;
- the **language index** deliberately excludes the profile repository and only
  mixes real project repositories.

When you publish project repositories, the languages panel fills automatically
on the next stats run. The project section is separate: only add projects that
actually exist.

The technology list is a **learning map**, not a proficiency claim. The
**Currently Exploring** list is the same: interests and directions, not a CV.

---

## 1. Create the special profile repository

GitHub shows a repository's README on your profile when the repository name
matches your username exactly.

1. Sign in to GitHub as `1022thiruvarshan-CTRL`.
2. Click **+ → New repository**.
3. Repository name: `1022thiruvarshan-CTRL` — exactly, including the `CTRL`.
4. Visibility: **Public** — required for a profile README.
5. Leave **Add a README file** unchecked so there is no conflicting README.
6. Create the repository.

If the special repository already exists, open it and use it. Do not create a
second repository with a different name — the profile README will not appear.

> **A public repository is required.** GitHub shows a profile README only when
> the repository is public. If you make it private, the README disappears from
> your profile.

---

## 2. Enable Actions write permission

Do this before the first upload so the first automated commit can succeed.

1. Open the repository.
2. Go to **Settings → Actions → General**.
3. Under **Actions permissions**, choose **Allow all actions and reusable
   workflows** (or at least allow the actions listed below).
4. Under **Workflow permissions**, choose **Read and write permissions**.
5. Click **Save**.

The workflows use the repository's built-in `GITHUB_TOKEN`; you do **not** need
to create a personal access token and you do **not** need to add a secret.

---

## 3. Upload the files

Upload the **contents** of this package to the root of the repository. Keep the
folder structure exactly as delivered — the README uses relative paths such as
`assets/banner.jpg`, and GitHub paths are case-sensitive.

### Option A — GitHub website (no tools)

1. In the repository, click **Add file → Upload files**.
2. Drag in `README.md`, `SETUP.md`, and the folders `assets`, `data`, `scripts`,
   and `.github`.
3. If the repository already has a `README.md`, delete or replace the old one
   first so there is only one.
4. Commit directly to the `main` branch. Use one commit for all files, so the
   workflows see the complete package.
5. Confirm that these two files exist:
   - `.github/workflows/update-stats.yml`
   - `.github/workflows/snake.yml`

If your browser's file picker does not show the `.github` folder, create the
workflows manually:

1. **Add file → Create new file**.
2. Type the full path as the filename: `.github/workflows/update-stats.yml`.
3. Paste the contents of the matching local file.
4. Commit, then repeat for `.github/workflows/snake.yml`.

### Option B — GitHub Desktop (recommended on Windows)

GitHub Desktop includes Git, so you do not need a separate Git installation.

1. Install and sign in to [GitHub Desktop](https://desktop.github.com/).
2. If the special repository exists: **File → Clone repository** and clone
   `1022thiruvarshan-CTRL/1022thiruvarshan-CTRL`.
3. If it does not exist yet: **File → New repository**, name it exactly
   `1022thiruvarshan-CTRL`, choose a local folder, and create it.
4. Copy all delivered files and folders into the local repository folder.
   Include the dot-prefixed `.github` folder.
5. Return to GitHub Desktop. Review the changes and commit them with a message
   such as `Add profile README and automation`.
6. Click **Publish repository**. Keep **Keep this code private** unchecked.
7. If the repository ended up with a different name, rename it on GitHub to
   `1022thiruvarshan-CTRL` and make sure it is public.

> **Do not rename the repository to something like `profile-readme`.** The name
> is what makes the README appear on your profile.

---

## 4. Run both workflows once

Open **Actions** in the repository.

### Generate Contribution Snake

1. Select **Generate Contribution Snake** in the left sidebar.
2. Click **Run workflow → Run workflow** on the `main` branch.
3. Wait for the green check.
4. The job replaces `assets/snake.svg` with the generated snake and commits it
   as `github-actions[bot]`.

The file currently in the package is a designed fallback. It keeps the README
complete before Actions is enabled, so there is never a broken image.

### Refresh GitHub Signal

1. Select **Refresh GitHub Signal**.
2. Click **Run workflow → Run workflow**.
3. Wait for the green check.
4. The job refreshes:
   - `assets/github-signal.svg`
   - `data/github_snapshot.json`

Reload your GitHub profile after both runs. Use a hard refresh
(<kbd>Ctrl</kbd> + <kbd>F5</kbd> on Windows) if GitHub has cached the old image.

---

## 5. What runs automatically

| Workflow | File | Schedule | Result |
| --- | --- | --- | --- |
| Refresh GitHub Signal | `.github/workflows/update-stats.yml` | 04:17 UTC daily | Re-renders the stats dashboard and snapshot |
| Generate Contribution Snake | `.github/workflows/snake.yml` | 03:23 UTC daily | Replaces `assets/snake.svg` with the current snake |

Both workflows can also be started by hand. They share a concurrency group, so
they will not push at the same moment; if both are requested together, one
waits for the other.

The automation commits with `[skip ci]` and changes only its own generated
files. GitHub may delay scheduled jobs during busy periods. Scheduled workflows
also run from the default branch only.

> GitHub can disable scheduled workflows after a long period without repository
> activity. The daily generated commits normally keep the repository active. If
> the schedule stops, open **Actions**, enable the workflow, and run it once.

---

## 6. Customize the README

### Banner and display name

The banner artwork lives in `assets/banner.jpg` (1920 × 1080 JPEG). To change
it, replace that file with a new image of the same name, or point the banner
`<img>` in `README.md` at the new asset. Also update:

- the greeting in `README.md` (`Hey, I’m Thiru ✦`);
- the banner `alt` text in `README.md`;
- `DISPLAY_NAME` in `scripts/update_stats.py` (metadata only);
- the page title/metadata if you create a fork with a different name.

### Tagline, roles, and typing animation

- The tagline is the sentence under the typing animation in `README.md`.
- The typing roles are in the `lines=` parameter of the
  `readme-typing-svg.demolab.com` URL:
  - separate roles with `;`;
  - encode spaces as `+`;
  - keep query separators as `&amp;` in the HTML.
- The background was intentionally omitted, so the animation is transparent on
  GitHub's page.
- Remove `&amp;repeat=true` if you want the animation to run once. Keep the
  roles factual.

### Bio card

`assets/bio.svg` is a self-contained 1120 × 754 card themed like the reference
profile section: flat GitHub-dark background (`#0D1117`, so it blends into
GitHub's dark theme), centered heading, bio text on the right and two animated
stickers on the left. The Hollow Knight GIF is embedded as 25 PNG frames
(40 ms each, 1 s loop) at the top-left; the pixel emoji GIF is embedded as
8 outlined PNG frames (140 ms each, 1.12 s loop) at the bottom-left. Both play
with SVG (SMIL) animation and fall back to frame 0 when animation is not
supported. The text lives in the `<text>` and `<tspan>` elements inside the
SVG. Edit the text there (or replace the file with a new card) and keep the
`alt` text in `README.md` in sync.

### Technology stack (optional)

The live README no longer includes the `02 / Toolbox` section. The icon files
remain in `assets/stack/` if you want to add a tool row back. Each row is a set
of `<img>` tags with a caption, for example:

```html
<img src="assets/stack/tool-name.svg" width="44" height="44" alt="Tool name" title="Tool name">&nbsp;
```

Keep `width="44" height="44"`, a meaningful `alt` and `title`, and the icon file
in `assets/stack/`. Icons can be downloaded from
[Skill Icons](https://skillicons.dev/) or [Iconify](https://iconify.design/).
See `assets/stack/SOURCES.md` for the sources used here. Product names and
logos are trademarks of their owners; the icons identify the tools and do not
imply endorsement.

### Featured projects

The empty state is intentional. When a real public project exists:

1. Copy the commented project-card template at the end of section
   `04 / Featured Projects` in `README.md`.
2. Replace every bracketed placeholder.
3. List only the technology icons that the project actually uses.
4. Link only to the real repository.
5. Remove the vault image and empty-state copy, or keep the archive image as a
   section visual and add the cards below it.

Do not add fictional case studies, screenshots from other people's projects, or
claims that are not visible in the repository.

### Social and contact links

The commented block near `06 / Connect` contains examples. Uncomment only the
accounts that genuinely exist. Use `mailto:` only if you are comfortable
publishing that address. The live README currently lists GitHub only because no
other public accounts were provided or verified.

### Section order

The README is numbered `01` through `06`. If you reorder sections, renumber the
headings too, and keep the divider placement consistent.

---

## 7. How the stats script works

`scripts/update_stats.py` uses only the Python standard library and requires
Python 3.10 or newer (the workflow pins Python 3.13). It reads:

- the public GitHub profile (repositories, followers, following);
- the public repository list and per-repository language byte counts;
- the public contribution calendar from
  `github-contributions-api.jogruber.de`.

It writes:

- `assets/github-signal.svg` — the self-hosted dashboard;
- `data/github_snapshot.json` — the last verified data.

### Safety and fallback behavior

- The GitHub token is used only for requests to `api.github.com`. It is
  **never** sent to the third-party contributions service.
- If a live request fails but a valid snapshot exists, the script re-renders the
  last verified snapshot. The displayed "last updated" timestamp stays at the
  last successful live fetch instead of pretending the data is fresh.
- If there is no snapshot and the contribution source fails, the script exits
  without writing new statistics. It does not invent numbers.
- The workflow commits the generated files only when something changed. If the
  generated assets are unchanged, the auto-commit action simply does nothing.

### Local run

From the repository root:

```powershell
python scripts\update_stats.py
```

Optionally, for a higher GitHub API rate limit:

```powershell
$env:GITHUB_TOKEN = "your_token_here"
python scripts\update_stats.py
Remove-Item Env:\GITHUB_TOKEN
```

The token is optional for this small profile. **Never commit a token.** Do not
put one in `README.md`, `SETUP.md`, the script, or a workflow file. The GitHub
Actions workflow uses the short-lived built-in `GITHUB_TOKEN` automatically.

You can syntax-check the script with:

```powershell
python -m py_compile scripts\update_stats.py
```

### Language mix rules

The language index:
- excludes forks and archived repositories;
- excludes the special profile repository (`1022thiruvarshan-CTRL`) and a
  `.github` repository;
- shows the top four languages plus an "Other" row when more than five appear;
- stays in its empty state until a real project repository exists.

### Changing the account

If you ever rename your GitHub account:

1. Rename the profile repository to match the new username.
2. Update the profile URLs and badge URLs in `README.md`.
3. Update the absolute workflow links in `README.md`.
4. Update the username default in `scripts/update_stats.py` if you run it
   locally. In Actions, `github.repository_owner` adapts automatically.
5. Update the project links and any text that names the old account.
6. Re-run both workflows.

---

## 8. Troubleshooting

### The README is not showing on my profile

Check, in order:

1. The repository is public.
2. Its name matches your username exactly.
3. `README.md` is at the repository root, not in a subfolder.
4. It is on the default branch (`main`).
5. The repository has at least one commit.
6. Give GitHub a minute, then hard-refresh.

### The Actions tab is empty or workflows are missing

- The files must be at `.github/workflows/` in the repository root.
- The filenames must end in `.yml`.
- Actions must be enabled in **Settings → Actions → General**.
- If the repository is brand new, the workflow may need a push to the default
  branch before the **Run workflow** button appears.

### A workflow fails with a 403 or "Resource not accessible by integration"

Set **Settings → Actions → General → Workflow permissions** to **Read and write
permissions**, save, and re-run. The built-in token needs `contents: write` to
commit the generated images.

If your default branch has protection rules, allow GitHub Actions to push, or
run the script locally and commit `assets/github-signal.svg` and
`data/github_snapshot.json` yourself.

### The snake is still the fallback panel

- Run **Generate Contribution Snake** manually and read the failing step.
- Confirm the repository is public and the default branch is `main`.
- Confirm **Read and write permissions** is enabled.
- The workflow writes `assets/snake.svg`; if the action fails, the deliberate
  fallback remains in place. A missing snake is not a broken image.

### The stats card is not changing

- Open **Actions → Refresh GitHub Signal** and inspect the log.
- If the source API is temporarily unavailable, the script keeps the last
  verified snapshot and timestamp; the card can legitimately stay unchanged.
- Run the script locally to see the actual network error.
- A brand-new account may have very little data; the card is designed for that.

### The language panel is empty

That is expected until there is at least one public **project** repository with
detected language bytes. The profile repository is excluded on purpose. Publish
a real project and run **Refresh GitHub Signal** again.

### Images are broken on the profile but work locally

- Keep the exact folder structure: `assets/banner.jpg`, `assets/bio.svg`, `assets/stack/...`, etc.
- GitHub paths are case-sensitive even if Windows is not.
- Do not rename `assets/` or move the README into a subfolder.
- Absolute `raw.githubusercontent.com` URLs are not needed; relative paths are
  part of the profile-repository design.

### The typing animation, profile-view counter, or badge does not load

The typing animation, Shields badges, and profile-view counter are the only
runtime third-party images. The core visuals (banner, cards, icons, snake) are
committed files.

If one of those services is unavailable:

- the `alt` text still describes the content;
- you can remove the badge;
- or replace the typing image with a static line / another animation service.

The profile remains functional without them.

### The contribution number differs from GitHub's graph

The card uses the public contribution calendar feed. GitHub's own graph can
differ for private contributions, timezone boundaries, cached responses, or
changes in GitHub's counting rules. The card intentionally reports the public
feed rather than inventing a total.

### Everything looks wrong in light mode

The assets are designed for a dark page. GitHub's dark theme is the intended
presentation. Set **Settings → Appearance → Dark** if you want the page to match
the artwork.

### GitHub still shows the old image

GitHub's image proxy and your browser can cache README images. Hard-refresh the
profile, wait a minute, or check the file directly in the repository. The image
URL stays the same, so the repository's latest committed SVG is what eventually
appears.

---

## 9. Pre-publish checklist

- [ ] Repository name is exactly `1022thiruvarshan-CTRL`
- [ ] Repository is public
- [ ] `README.md` is at the root of the default branch
- [ ] `assets/`, `data/`, `scripts/`, and `.github/` were uploaded
- [ ] Actions permissions are enabled and workflow permissions are read/write
- [ ] **Generate Contribution Snake** ran successfully
- [ ] **Refresh GitHub Signal** ran successfully
- [ ] The profile shows the banner and dashboard
- [ ] Every fact, link, and project in the README is real
- [ ] Social links were added only if the accounts genuinely exist

---

## 10. Credits

- Icons: [Skill Icons](https://skillicons.dev/) (MIT), with the Autodesk Maya
  path from [Simple Icons](https://simpleicons.org/) (CC0) and the Adobe
  Substance 3D Painter tile from
  [theSVG](https://thesvg.org/) via Iconify (MIT).
- Typing animation: [readme-typing-svg](https://github.com/DenverCoder1/readme-typing-svg)
  by DenverCoder1.
- Contribution snake: [Platane/snk](https://github.com/Platane/snk).
- Public contribution data:
  [github-contributions-api.jogruber.de](https://github.com/grubersjoe/github-contributions-api).
- Badges: [Shields.io](https://shields.io/) and
  [komarev.com](https://komarev.com/ghpvc/).
- Automation: [actions/checkout](https://github.com/actions/checkout),
  [actions/setup-python](https://github.com/actions/setup-python), and
  [git-auto-commit-action](https://github.com/stefanzweifel/git-auto-commit-action).

All product names and logos are trademarks of their respective owners. They are
used here to identify the tools being learned and do not imply endorsement.
