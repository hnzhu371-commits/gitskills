# Gitskills

**A gallery of GitHub projects with their real demo footage — plus a browsable index of agent skills.**

Not an "awesome list" that only hands you links, and not a skill store that picks for you. Project cards use the authors' own demos and interface screenshots, so the detail page shows what it actually looks like when it runs. The skills side lays out 3,978 `SKILL.md` files by category, risk level and Claude / Codex compatibility, so you can pick one for your own agent.

- Live site: <https://gitskills.hnzhu371.workers.dev/>
- Chinese / English: append `?lang=en` or use the `EN` toggle in the header
- Stack: Cloudflare Worker (server-rendered home + GitHub OAuth) and static assets (single-page React). No database.

## Demo

Four clips, following the paths people actually take: home → discovery → project detail → skills.

<p align="center">
  <img src="docs/gifs/01-hero.gif" width="330" alt="Home: rotating hero, three-step intro, project cards">
  <img src="docs/gifs/02-projects.gif" width="330" alt="Discovery: 318 project cards with category filters">
</p>
<p align="center">
  <img src="docs/gifs/03-detail.gif" width="330" alt="Project detail: three steps, the author's own demo, similar projects">
  <img src="docs/gifs/04-skills.gif" width="330" alt="Skills: row entries with category and risk filters">
</p>

Full tour (58 s, 1080p, includes switching to English): [docs/tour.mp4](docs/tour.mp4)

### Screenshots

<p align="center">
  <img src="docs/screens/01-home.webp" width="700" alt="Home: hero and all projects">
</p>
<p align="center">
  <img src="docs/screens/02-projects.webp" width="336" alt="Discovery: project grid">
  <img src="docs/screens/03-detail.webp" width="336" alt="Project detail">
</p>
<p align="center">
  <img src="docs/screens/04-skills.webp" width="336" alt="Skills index">
  <img src="docs/screens/05-skills-filter.webp" width="336" alt="Skills filtered by risk">
</p>
<p align="center">
  <img src="docs/screens/06-latest.webp" width="336" alt="This week's additions">
  <img src="docs/screens/07-home-en.webp" width="336" alt="English home page">
</p>

## The problem it tries to solve

Figuring out what a GitHub project actually does is the slow part: the README opens with badges and install steps, while the real screenshots or demo video are buried far below — or are AI-generated illustrations. Finding an agent skill has the mirror problem: thousands of `SKILL.md` files mixed together, with no easy way to tell which is safe or which one your tool can actually consume.

Gitskills does two things:

1. **Lay the projects out for you.** The 44 curated projects lead with a real demo pulled from their own READMEs — video when a file is available, a genuine interface screenshot otherwise — annotated with demo count, stars, language and category. The detail page collects every demo asset plus a short "how to start" note.
2. **Lay the skills out for you.** 3,978 skills, each tagged with category, risk level (safe / high-privilege / offensive / unlabeled), license, and whether it can be handed straight to Claude or Codex — described in both Chinese and English.

## Pages

| Page | Route | What it does |
| --- | --- | --- |
| Trending | `#/` | Server-rendered first paint: a hero carousel of featured projects, the full project grid, category chips, and three sorts (shuffle / most stars / recently updated) |
| Latest | `#/latest` | Skill-type repos created last week (Mon–Sun), top 40 by stars, refreshed every Monday |
| Skills | `#/skills` | Full index of 3,978 skills, filterable by category, risk, Claude/Codex support, and sortable by date or name |
| Topics | `#/topics` | 8 curated collections organized by what you want to do (e.g. "one-sentence short video"), each offering a path rather than a pile of links |
| Star | `#/saved` | Projects you saved — stored in this browser's localStorage, no sign-in needed |
| Detail | `#/p/<id>`, `#/r/<owner__repo>`, `#/s/<skill-id>` | Project detail (all demo assets + getting-started notes), repo detail (Chinese summary + official cover), skill detail |

Also: bilingual switching (`?lang=` or the `gs_lang` cookie), global search, and a "shuffle" that reshuffles the grid on every visit — while keeping the server-rendered order identical to what the client hydrates into.

## Data at a glance

| Dataset | Count | Notes |
| --- | --- | --- |
| Curated projects | 44 | Hand-picked creative/practical projects; card media comes from their READMEs |
| Repo pool | 274 | GitHub repos under `topic:skills`-style topics with >5,000 stars, sorted by stars |
| Projects total | 318 | The two above, merged into "All projects" |
| Agent skills | 3,978 | Sourced from the skill index of [`sickn33/agentic-awesome-skills`](https://github.com/sickn33/agentic-awesome-skills) |
| Skill categories | 82 | SEO, security, 3D modeling, design, video, programming languages, … |
| Topics | 8 | Organized by use case |
| Weekly new repos | 40 | Skill-type repos created in the previous week |
| Media assets | 1,432 files / 33.8 MB | webp previews and thumbnails, mp4 demos — all content-hash named |

Snapshot: `data.json` has `checkedAt` = `2026-12-28`, catalog version `2.0.0`.

## Architecture

```
Browser
  │  GET /
  ▼
Cloudflare Worker (worker.js)
  ├─ /             → fetch shell.html, inject the server-rendered grid into #root, then window.__BOOT__
  ├─ /api/auth/*   → GitHub OAuth (HMAC-signed cookie, no database)
  └─ everything else → env.ASSETS (public/ served straight from the edge)
        public/
          ├─ shell.html      the SPA shell (inline React + htm runtime, all styles, all strings)
          ├─ app-runtime.js  bundled React / ReactDOM / htm
          ├─ data.json       44 curated projects + 8 topics + category table
          ├─ repos.json      274-repo pool
          ├─ skills.json     3,978 skills + 82 categories + 5 risk levels
          ├─ latest.json     weekly top 40
          └─ media/          webp previews (with -sm thumbnails), mp4 demos under v/
```

No framework and no build step in the request path: `shell.html` carries the React + htm runtime inline, `app-runtime.js` is a pre-built vendor bundle, and the Worker only assembles the first paint, forwards assets and handles four OAuth routes.

## A few implementation notes

- **The first paint is server-rendered, and its order matches the client.** The Worker shuffles cards with the exact same `shuffleBy` implementation and seed as the front end, then hands the seed over via `window.__SEED__`. SSR order and post-hydration order are identical — no flicker, no re-sorting.
- **The shell file has a different name on purpose.** It is `shell.html`, not `index.html`, and is fetched with `?v=<timestamp>` on every SSR pass, so edge caches can't pin an old build.
- **Bilingual at three layers.** The server picks the language from `?lang=` / the `gs_lang` cookie and sets `<html lang>`; the front end holds `key: [zh, en]` string tables; data fields (project subtitles, topic titles, skill descriptions) carry both languages in the JSON.
- **Sign-in only answers "who are you".** OAuth requests the minimal `read:user` scope; the profile comes back in an HMAC-SHA256-signed `HttpOnly; Secure; SameSite=Lax` cookie (30 days). **Nothing is persisted and no access token is stored.** Saving a project is plain localStorage — no network call.
- **Media is content-hashed and dual-size.** Images are converted to webp and named by content hash (change the image, get a new name — no cache busting needed), each with a `-sm` thumbnail for cards; demo videos are transcoded to small mp4s with a single frame extracted as the poster.

## Run it locally

```bash
# Node 18+; a Cloudflare account only matters at deploy time
cd cloudflare
npx wrangler dev            # http://localhost:8787
npx wrangler deploy         # ships to workers.dev
```

OAuth needs three variables:

```bash
npx wrangler secret put GITHUB_CLIENT_SECRET   # your OAuth App's client secret
npx wrangler secret put SESSION_SECRET         # any long random string used to sign cookies
# GITHUB_CLIENT_ID lives in wrangler.toml under [vars] — a client ID is public by design
```

Create a GitHub OAuth App with the callback set to `https://<your-domain>/api/auth/callback` and scope `read:user`. If any of the three variables is missing, `/api/auth/login` returns an explanatory page instead of a 500.

## How the data is built

`_build/` holds a Python pipeline, run in this order:

| Script | What it does | Output |
| --- | --- | --- |
| `collect.py` | Searches candidate projects, parses README demo hints | `candidates.json` |
| `fetch_images.py` | Downloads README images, validates, converts to webp + thumbnail | `pool.json` + `media/*.webp` |
| `scan_videos.py` / `probe_videos.py` | Scans README video hints, probes size and type | `videos_scan.json` / `video_probe.json` |
| `convert_videos.py` | Downloads demos, transcodes to small mp4, extracts poster frames | `video_index.json` + `media/v/*` |
| `curate.py` | Assembles site data (aligned with GitSteam's catalog shape) | `public/data.json` |
| `fetch_repos.py` | Fetches skill-type repos (>5,000 stars) | `public/repos.json` |
| `fetch_og.py` / `fetch_cover_repo.py` / `fix_src.py` | Fills repo covers with official OG cards or real README images | `media/og/`, `media/repo/` |
| `skills_build.py` / `skills_v2.py` | Cleans the AAS skill index into categories and risk fields | `public/skills.json` + `media/cats/` |
| `translate_skills.py` | Concurrently translates English descriptions into one-line Chinese (sharded, resumable) | `zh_part_*.json` → `zh.json` |
| `latest_build.py` | Fetches skill-type repos created last week, top 40 | `public/latest.json` |
| `i18n_apply.py`, `i18n_patch*.py` | Extracts Chinese string literals into tables and adds English | edits `shell.html` / `worker.js` |
| `hash_rename.py` | Renames media by content hash and updates the JSON | `media/*` |

A routine project-card refresh is `collect → fetch_images → scan_videos → convert_videos → curate → hash_rename`; the skills index refreshes with `skills_v2 → translate_skills`; the weekly digest is a single `latest_build.py` run.

> The GitHub-facing scripts read `GITSKILLS_GH_TOKEN` from the environment (unauthenticated calls get rate-limited). They run on your machine only — the live site never depends on them.

## Repository layout

```
gitskills/
├─ cloudflare/
│  ├─ worker.js         Worker entry: SSR home, four OAuth routes, asset passthrough
│  ├─ wrangler.toml     ASSETS binding, run_worker_first = ["/", "/index.html", "/api/*"]
│  └─ public/           site assets (see the architecture diagram above)
├─ _build/              data collection / cleaning / translation / build scripts (Python 3.10+)
├─ docs/screens/        screenshots for the README (pending)
├─ LICENSE
├─ README.md            Chinese
└─ README.en.md         English
```

Intermediate JSON in `_build/` (candidate pool, translation shards — roughly 200 MB) is not committed; only the scripts are.

## Making it yours

- **Swap the data source:** `data.json` / `repos.json` / `skills.json` / `latest.json` are four plain JSON files; their shapes are defined in `_build/curate.py` and `skills_build.py`. Replace one and the front end keeps working as long as the fields line up.
- **Add a category:** `cats` in `data.json` and `CAT_LABEL` / `R_SUB` in the Worker share one vocabulary — change both, otherwise SSR and the client will disagree on category counts.
- **Add a language:** string tables in `shell.html` are `key: [zh, en]`; extend to a third column. On the Worker side, the `?lang=` branch plus `SUB_EN` / `TAG_EN` need a matching entry.
- **Restyle:** every style lives in `<style>` inside `shell.html`, with variables under `:root` (dark base, one warm-gold accent). No external CSS.

## Known limitations

- Screenshots and demo clips inside cards belong to their respective project authors. This repo only indexes and displays them — check the original repo's license before reuse.
- Star counts and descriptions are snapshots taken at crawl time, not live values.
- Categories are inferred by keyword rules (`R_SUB` / `R_SCENE`) and will occasionally be wrong; the Worker and the client each hold a copy of those rules, so a change must be made in both.
- Sign-in is identity-only: no cloud saves, no cross-device sync.

## Credits

This project exists because of other people's work — three things deserve naming:

- **[GitSteam](https://gitsteam.51winwin.com/zh/)** — the closest reference. Its idea of using each author's official demo footage as the project card, grouping projects by use case, and serving one shared catalog across languages is where Gitskills' whole information architecture started; `data.json`'s catalog shape follows it.
- **[agentic-awesome-skills](https://github.com/sickn33/agentic-awesome-skills) (AAS)** — all skill data comes from this repo's machine-readable index (3,978 `SKILL.md` files, 82 categories). Without it, half of this site would not exist.
- Repo covers come from each project's README and GitHub's official OG images (`opengraph.githubassets.com`).
- The inline runtime is [React](https://react.dev/) + [htm](https://github.com/developit/htm) (MIT); the site and OAuth run on [Cloudflare Workers](https://workers.cloudflare.com/); data comes from the [GitHub REST API](https://docs.github.com/rest).
- And the authors of the 300+ indexed projects — every card is something someone actually built.

## License & disclaimer

- The code in this repository (Worker, shell, build scripts) is released under the MIT License — see [LICENSE](LICENSE).
- Indexed projects, screenshots and demo videos remain the property of their authors. This project does not redistribute their code; it shows official media and links back to the original repo.
- Star counts and timestamps are not guaranteed accurate. Risk levels for skills are inferred from author declarations and keywords — they are not a security audit. Look at what a skill actually touches before you hand it to an agent.

---

<sub>Built with Cloudflare Workers · React · Python. Data snapshot 2026-12-28.</sub>
