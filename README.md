# PDXfixIT privacy policies

The privacy policy for each app the Sandberg family makes, served at https://privacy.pdxfixit.com/ by a Cloudflare
Worker (static assets only, no script).

| App | Policy |
|---|---|
| Arrow-Rama (Android and Wear OS puzzle game) | https://privacy.pdxfixit.com/arrowrama/ |
| Noodle Pads (web soundboard) | https://privacy.pdxfixit.com/noodlepads/ |
| Minefield (Android mine-clearing puzzle and adventure) | https://privacy.pdxfixit.com/minefield/ |

The index at https://privacy.pdxfixit.com/ lists every app. GitHub Pages is not used. This repo was renamed from
`arrowrama-privacy`; GitHub redirects the old name for git, but update any remote or link that still uses it.

## This repo owns the pages

An app supplies its policy **text**. This repo owns how every page looks and how it is made, so the pages stay
consistent with each other and with pdxfixit.com, and no app repo needs a page generator.

```
src/<app>/policy.md      the policy text for one app (the only thing an app changes)
src/_shared/<name>.md    text shared by every app's policy, included with `@include <name>`
apps.json                the repos the policies depend on, and the shared text each has confirmed
build.py                 src/ -> public/<app>/index.html and public/index.html
tools/send.sh            an app's `just policy` runs this: takes its policy in a scratch worktree and lands it (the one copy of that logic)
tools/take.sh            takes an app's policy file into src/<app>/policy.md, builds, tests, commits (just take)
tools/shared.py          which apps still have to check the shared text (just owed, just confirm)
public/                  what is deployed: built pages, plus files kept by hand (below)
site/wrangler.toml       the Worker and its custom domain
site/verify.sh           after a deploy, checks the live site matches public/
.github/workflows/       deploy.yml
```

### Change a policy

1. Edit `src/<app>/policy.md` (an app's own sections; for noodlepads, isopix, arrowrama, orbit and minefield it is a copy, below), or `src/_shared/<name>.md` (text every app shares, below), and
   set `updated:` in that file's front matter to the new date.
2. Run `python3 build.py` and commit `src/` and `public/` together.
3. Land it on `main` with `just land` (it pulls `main` first, runs `just test`, pushes). The deploy does the rest.

### A policy written in the app's repo (a copy here)

Noodle Pads, Isopix, Arrow-Rama, Orbit and Minefield each keep their policy beside their code, as `docs/privacy-policy.md` (the
format below, with its `@include` lines). `src/<app>/policy.md` here is a word-for-word copy that the app's agent makes
in the same task; nothing fetches it, and no CI link joins the repos.

- In the app repo: edit `docs/privacy-policy.md`, bump `updated:`, commit it, get it on the app's `main`, then run
  `just policy`. The recipe is the same in the first four apps (only the app name differs): it finds this checkout (`$PRIVACY`,
  else `../privacy` beside the app's main checkout, else a clone in `${XDG_CACHE_HOME:-~/.cache}/privacy`) and runs its
  `tools/send.sh <app> docs/privacy-policy.md`. `--dry-run` stops after the take and shows the commit that would land.
- `tools/send.sh <app> <policy file> [--dry-run]` (plain shell) is the one place that logic lives, as flarepress's
  `land.sh` is for landing. It refuses a policy file with uncommitted changes and, on a real run, an app `HEAD` that is
  not on the app's `origin/main`. It fetches this repo, makes a throwaway worktree of `origin/main` on its own branch
  (this checkout is never switched or dirtied; a clean checkout on `main` is fast-forwarded), runs `just take` there with
  `TAKE_SHA` set to the app's `HEAD`, then `just land`, and removes the worktree. A landing that fails keeps the worktree
  and prints where it is. `tests/test_send.py` runs it against fake origins and stub recipes.
- `just take <app> <file>` (`tools/take.sh`, plain shell) copies the file to `src/<app>/policy.md`, runs
  `python3 build.py` and `just test`, and commits `src/<app>/policy.md` and `public/` (message from `TAKE_MESSAGE`, else
  `docs: <App>: policy from <app>@<sha>` when `TAKE_SHA` is set). It does not push. It refuses an app folder that does not
  exist, a file without front matter holding `name:`, `blurb:` and `updated:`, a changed text whose `updated:` is not a
  real date, is in the future (UTC), or is not later than the site copy's (the same day counts only when it is today, UTC,
  so a second edit that day goes in), and uncommitted changes here. A failed build or test puts `src/` and `public/` back
  as committed. Nothing changed: it says so and exits 0.
- Never edit those five `policy.md` files here. Shared blocks (`src/_shared/`) are still edited here, below.
- A new app: make `src/<app>/` with a first `policy.md` on purpose, add it to `apps.json`, then take from the app.

### When an app and its policy must agree

`apps.json` lists the repos the policies depend on: each app with a page, and two with none that are listed for
the shared text on usage data and feedback: `telemetry`, and `flarepress`, whose `events/` files apps copy in. This repo is public, so a commit or pull request here must not
describe an unreleased feature.

**The app changes.** These count: data collected, stored or sent that was not before, or no longer is; who receives it;
how long it is kept; a default or a switch; a permission; a new third-party service or library that makes requests; how
a person deletes their data. In the same task, before the change is released:

1. Edit the app's `docs/privacy-policy.md` and bump `updated:`. The owner approves the wording.
2. Once that is on the app's `main`, send it here with `just policy`. A cloud session that may push only its own branch
   opens a pull request here instead: `TAKE_SHA=<app sha> just take <app> <file>` on that branch commits the copy.
3. If the change makes a shared block (`src/_shared/`) false, open a pull request here with the new shared wording and
   hold the app's release until the owner approves it. A repo with no page (`telemetry`, `flarepress`) starts at this step.

**The shared text changes.** A block is a promise about code in other repos, so each of them has to check it:

1. `just owed` lists every app that has not confirmed the shared text as it reads now. Whoever changed the text tells
   those repos' agents. A message that goes astray loses nothing: the app stays on the list.
2. The app's agent runs `just owed <app>` on this repo's current `main`, reads the blocks it names, and checks the code
   against every statement in them. Where they differ, the code or the text changes, and the owner decides which.
3. When they agree, `just confirm <app> <app sha>` records it in `apps.json`; commit that and land it here.

`just owed` only reports. It does not stop a deploy, because the text has to be live before an app can be asked.

### Shared text

Text every app shares is written once, in `src/_shared/`:

```
src/_shared/rules.md      the rules every app follows, how long we keep data, children
src/_shared/closing.md    changes and contact
src/arrowrama/policy.md   what the game sends, deleting data; includes the two above (no intro of its own)
```

A policy includes a partial with a line of its own, with blank lines around it: `@include rules`. A partial is the
same Markdown subset with front matter `updated:` only; it has no `# Title` and no `@include` of its own.

A page's "Last updated" is the newest of its own `updated:` and the `updated:` of each partial it includes. So
changing a shared file and bumping its date updates every app's page together, and no page can show a date older
than the shared text it carries. A section only one app has stays in that app's `policy.md`.

Never edit `public/<app>/index.html`, `public/index.html` or `public/_headers` by hand. The deploy runs
`python3 build.py --check` first and fails if `public/` is not exactly what `src/` builds.

A policy page has no introduction: what is true of every app (all ages, no ads, no tracking) is said once on the index, in `INDEX_NOTE` in `build.py`.

### Add an app

Add `src/<app>/policy.md` (the folder name is the URL path: lowercase letters, digits, hyphens), add the app to
`apps.json`, and run `python3 build.py`. The index lists it, always alphabetically by `name:` (case ignored). There is no way to set an
order, and a hand-reordered `public/index.html` fails the deploy's `build.py --check`.

### The policy.md format

A front matter block, then a small Markdown subset. `build.py` documents it at the top and rejects anything else.

```
---
name: Arrow-Rama                              # the app's name, as the index lists it
blurb: A puzzle game for Android and Wear OS  # the subheadline, and the line under the name on the index
updated: 16 October 2026                      # "Last updated" in the page header
url: https://isopix.app/                      # optional: where to get the app; the index links it (https only)
---
# Arrow-Rama privacy policy        the headline; one per page, first
## A heading
A paragraph with **bold**, *italic* and a [link](https://example.com).
- a list item, one line each
```

`url:` is where the product lives: a Google Play address for an Android app, the site for a web app. The index shows a button in the right margin of the app's row (a globe for a web app, a play triangle for Google Play); `url: soon` (an Android app not on Google Play yet) shows a muted, dashed Play icon that is not a link, and every row is the same height. Replace `soon` with the Play address when the app is live. Links may go to `https:` or a path on this site. A link to another site opens in a new tab (`rel="noopener noreferrer"`); a path on this site opens in the same tab. A heading is one line, and a list is only `- ` lines.
A line `@include name` on its own pulls in `src/_shared/name.md`. The contact address is written `{contact}`; an
email address or a `mailto:` link in the text is an error (see below).

### The contact address

The contact address is protected from spam harvesters. It is not written in plain text anywhere in this repo's files
or on a page. `build.py` holds it reversed and base64-encoded; each page carries that string in a `data-c` attribute,
and one small inline script builds the `mailto:` link in the browser. With scripts off, a reader sees "privacy at
pdxfixit dot com". Write `{contact}` where a policy needs it. `build.py` refuses a plain address or a `mailto:` link in
`src/`, and refuses to build a page that would contain one.

The script is allowed by its hash in the CSP (`script-src 'sha256-...'`), so `public/_headers` is generated by
`build.py` too: the hash and the script cannot drift apart. What this does not cover: harvesters that run scripts,
people who read the address off the page and type it, and copies already in the git history, which is public and not
rewritten.

### Security hardening

- **Headers** (`public/_headers`, generated): a strict CSP (no other origins), `Permissions-Policy` denying camera,
  microphone, location, payment and sensors, `Cross-Origin-Opener-Policy` and `Cross-Origin-Resource-Policy`
  `same-origin`, `nosniff`, no-cache. **HSTS is not set here:** turn it on once for the whole zone in Cloudflare
  (SSL/TLS, Edge Certificates), so every subdomain gets the same policy.
- **`/.well-known/security.txt`** (RFC 9116, generated): its contact is a link to this repo's private vulnerability
  reporting (GitHub: Settings, Security, "Private vulnerability reporting"; turn it on), not an email address.
  `Expires` is a constant in `build.py` (`SECURITY_EXPIRES`): move it forward at least yearly. `build.py` warns in the
  last 60 days.
- **No second public address:** `workers_dev = false` and `preview_urls = false` in `site/wrangler.toml`, so the site
  is only on its custom domain.
- **Workflow:** actions float on their rolling major tag (`@v7`) and flarepress on `v1`, by the owner's decision: a
  breaking change fails the deploy at once instead of lingering. `persist-credentials: false` leaves no token in
  `.git/config`.
- **Verified after every deploy:** `site/verify.sh` checks every page and `security.txt` byte for byte, with the
  CSP header.

### The version in the footer

The lower-right corner of every page shows the short commit that was deployed, linked to it on GitHub. A commit cannot
contain its own hash, so `public/` holds the placeholder `BUILD_SHA` and the deploy runs `python3 build.py --stamp "$GITHUB_SHA"`
on its own checkout before it uploads (`site/verify.sh` then compares the live pages with the stamped files;
from an unstamped checkout of the deployed commit it does the stamping itself, in a temp file). Never commit
a stamped `public/`: `build.py --check` fails on it. To deploy by hand, stamp first.

### Preview locally

```
python3 build.py
python3 -m http.server -d public 8000     # http://localhost:8000/ (the _headers file is not applied locally)
```

`build.py` is stdlib-only, needs no network, and writes identical bytes every run.

## The look

The pages follow pdxfixit.com: the Newsreader serif, the brand brown (espresso in dark mode), orange accents, the
PDXfixIT badge at the top left, links back to pdxfixit.com. The CSS lives in `build.py`, so every page changes together.
The badge, the footer and the headline block are in the same file.

Three files in `public/` are kept by hand and shared by every page:

- `logo-art.webp`: the logo artwork behind the badge, copied from pdxfixit.com's source.
- `favicon.ico`: the favicon, from the same place.
- `newsreader.woff2`: a Newsreader variable font (weights 300 to 600) subset to printable ASCII plus
  `’ “ ” – — · ← → é ©`. A character outside that set falls back to Georgia. To add characters, fetch a new subset
  from Google Fonts with those characters in the `text=` parameter and replace the file.

## Hosting and deploy

- `site/wrangler.toml` defines the Worker `privacy-pdxfixit-com`, serves `public/`, and attaches the custom domain
  `privacy.pdxfixit.com`. `pdxfixit.com` must be a zone in the same Cloudflare account.
- `public/_headers` (generated by `build.py`) sets the response headers: no-cache, `nosniff`, a referrer policy and a
  strict CSP (no other origins; this site's own images and font, inline styles, and the one inline script, by hash,
  that builds the contact link). It is not served as a file.
- `.github/workflows/deploy.yml` runs on every push to `main` and by hand, with read-only `contents`, in this order:
  1. `python3 build.py --check`: `public/` is a clean build of `src/`.
  2. The commit is stamped into each page's footer.
  3. `wrangler deploy` through [flarepress](https://github.com/pdxfixit/flarepress), as pdxfixit/website does.
  4. `site/verify.sh`: every `public/**/index.html` is served byte for byte, with the CSP from `_headers`, five
     fetches in a row within 90 seconds. Cloudflare's edge can lag an upload, so one fetch proves nothing.
- Repo secrets: `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`. The token is this repo's own, scoped as
  pdxfixit/website's is: Workers Scripts: Edit, plus Workers Routes: Edit, DNS: Edit and Zone: Read on `pdxfixit.com`.
  No agent holds a token.
- To deploy by hand, from a checkout of flarepress: `just push /path/to/this/repo/site` (it uses
  `CLOUDFLARE_API_TOKEN` when set, else `wrangler login`). The workflow is the normal path.
- The `justfile` holds `test`, `take`, `owed`, `confirm` and `land`; there is no `site.conf`, as in pdxfixit/website: `build.py --check` and `site/verify.sh` do that work here.

### On the owner's Mac: the flarepress registry

flarepress's `just sites` (a read-only health check of every site) only sees site folders under
`~/.config/flarepress/sites/` (`$FLAREPRESS_SITES`). To register this one, from a flarepress checkout:

```
just link /path/to/this/repo/site         # a link named privacy.pdxfixit.com, from the site's first route
just sites privacy.pdxfixit.com
```

`just link` is safe to run again, and `just unlink privacy.pdxfixit.com` removes the link.

A folder without a `site.conf` is checked only for `/` answering 200; this site has no `site.conf`, so it is not
asked for `/version.json`.
