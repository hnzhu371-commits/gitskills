<p align="center"><img src="docs/brand/banner.png" alt="Gitskills — find the skill you need on Gitskills"></p>

# Gitskills

[中文](README.md) · [English](README.en.md)

**A gallery of GitHub projects with their real demo footage — plus a browsable index of agent skills.**

Not an "awesome list" that only hands you links, and not a skill store that picks for you. Project cards use the authors' own demos and interface screenshots, so the detail page shows what it actually looks like when it runs. The skills side lays out 3,978 `SKILL.md` files by category, risk level and Claude / Codex compatibility, so you can pick one for your own agent.

- Live site: <https://gitskills.hnzhu371.workers.dev/>
- Chinese / English: append `?lang=en` or use the `EN` toggle in the header
- Stack: Cloudflare Worker (server-rendered home + GitHub OAuth) and static assets (single-page React). No database.

## Demo

Four clips, following the paths people actually take: home → discovery → project detail → skills.

| | |
|:--:|:--:|
| ![Home: rotating hero, three-step intro, project cards](docs/gifs/01-hero.gif) | ![Discovery: 318 project cards with category filters](docs/gifs/02-projects.gif) |
| ![Project detail: three steps, the author's own demo, similar projects](docs/gifs/03-detail.gif) | ![Skills: row entries with category and risk filters](docs/gifs/04-skills.gif) |

### Screenshots

![Home: hero and all projects](docs/screens/01-home.webp)

| | |
|:--:|:--:|
| ![Discovery: project grid](docs/screens/02-projects.webp) | ![Project detail](docs/screens/03-detail.webp) |
| ![Skills index](docs/screens/04-skills.webp) | ![Skills filtered by risk](docs/screens/05-skills-filter.webp) |
| ![This week's additions](docs/screens/06-latest.webp) | ![English home page](docs/screens/07-home-en.webp) |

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
