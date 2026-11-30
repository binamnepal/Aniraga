# Aniraga

A full anime streaming site. Browse, search, track what you watch, and play episodes with automatic fallback between sources.

- **Frontend:** React 18 + Vite, hosted on Cloudflare
- **Backend:** Django + Django REST Framework (JWT accounts, library, comments)
- **Streaming API:** a small Node service (`api/`) that finds episodes and stream links
- **Catalog data:** [AniList](https://anilist.co) GraphQL API
- **Database:** PostgreSQL (Neon), or SQLite locally

```
Aniraga/
  api/        Node streaming API         port 4000
  backend/    Django + DRF               port 8000
  frontend/   React + Vite               port 5173
```

## How it works

```
Browser ──▶ Django ──▶ AniList          (catalog, search, schedule)
              │
              ├──────▶ Node API ──▶ source sites   (episodes, stream links)
              │
              └──────▶ PostgreSQL       (accounts, lists, progress, comments)
```

The browser only ever talks to Django. Django fetches catalog data from AniList, asks the Node API for episodes and streams, and proxies the video so sources that need a `Referer` header still play.

## Features

**Browsing**
- Spotlight carousel with auto-advance, swipe and a page glow matched to the poster
- Home shelves: trending, top airing, popular, most favorited, just completed, newly added, movies
- Top 10 by day, week or month, ranked by real episode starts on your site (falls back to AniList trending until there is traffic)
- Browse with filters: genres, type, status, season, year, sort, pagination and shareable URLs
- Live search suggestions; press `/` to focus the search box
- Weekly airing schedule in your local time zone with countdowns
- Anime pages: synopsis, facts, trailer, characters, related titles, recommendations, next-episode countdown

**Watching**
- Many sources merged into one episode list. If a source fails, the player **automatically tries the next one**, then the next server
- Sub / dub switch, source and server pickers
- HLS (hls.js), MP4 and embed playback; quality selector, playback speed, WebVTT subtitles
- Skip intro (optional auto-skip), auto-play next episode with a cancelable countdown
- Resume where you stopped; watched episodes are checked off; filler episodes are marked
- Keyboard: `Space`/`K` play, arrows seek, `J`/`L` ±10 s, `M` mute, `F` fullscreen, `N`/`P` next/previous
- Focus mode dims the page around the player

**Accounts**
- Register and sign in with username or email (JWT with automatic refresh)
- Continue watching, My list (watching / plan / completed / on hold / dropped), favorites, history
- Guests keep progress in their browser; it syncs to the account on sign in
- Comments and replies per anime and per episode
- Profile settings: change username, email, password

## Run it locally

You need three terminals. Requirements: Node 18+, Python 3.10+.

**1. Streaming API**
```bash
cd api
npm install
cp .env.example .env
node server.js              # http://localhost:4000
```

**2. Django backend**
```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env        # Windows: copy .env.example .env
python manage.py migrate
python manage.py createsuperuser   # optional, for /admin
python manage.py runserver  # http://localhost:8000
```

**3. Frontend**
```bash
cd frontend
npm install
cp .env.example .env
npm run dev                 # http://localhost:5173
```

Open http://localhost:5173. Check the backend is up at http://localhost:8000/health.

## Configuration

### Backend (`backend/.env`)

| Variable | What it does |
|---|---|
| `DJANGO_SECRET_KEY` | Long random string. Required in production. |
| `DJANGO_DEBUG` | `true` locally, `false` in production. |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated hosts, e.g. `api.example.com`. `.onrender.com` is already allowed. |
| `CORS_ALLOWED_ORIGINS` | Frontend origins allowed to call the API, e.g. `https://aniraga.example.workers.dev`. |
| `CSRF_TRUSTED_ORIGINS` | Needed for `/admin` over https. |
| `DATABASE_URL` | `postgres://USER:PASSWORD@HOST:5432/DBNAME`. Empty means local SQLite. |
| `ANIVEXA_API_URL` | Where the Node API runs. Default `http://localhost:4000`. |
| `REDIS_URL` | Optional shared cache. Set it if you run more than one worker. |

### Frontend (`frontend/.env`)

| Variable | What it does |
|---|---|
| `VITE_API_URL` | Django API base, e.g. `http://localhost:8000/api` locally or `https://your-backend.onrender.com/api` in production. |

### Streaming API (`api/.env`)

| Variable | What it does |
|---|---|
| `PORT` | Defaults to `4000`. |
| `CACHE_ENABLED` | `true` to use Upstash Redis caching. Optional. |

## API reference

Backend routes (all under the Django host):

| Route | Purpose |
|---|---|
| `GET /health` | Liveness check. `?db=1` also tests the database (503 if down). |
| `GET /api/home/` | Home page shelves |
| `GET /api/anime/browse/`, `/suggest/`, `/top/`, `/schedule/`, `/genres/` | Catalog |
| `GET /api/anime/<id>/` | Anime details |
| `/api/auth/register/`, `login/`, `refresh/`, `me/`, `change-password/` | Accounts |
| `/api/library/...` | Watchlist, favorites, progress, continue watching, history |
| `/api/comments/` | Comments and replies |
| `GET /api/streaming/episodes/<id>/` | Merged episode list across sources |
| `GET /api/streaming/watch/<id>/?provider=&audio=&ep=` | Stream links for one episode |
| `GET /api/streaming/proxy/` | Video proxy |
| `GET /api/streaming/warm/` | Wakes a sleeping Node API |

The Node API has its own `GET /health`, which returns `ok`.

## Deploying for free

This is the setup the project was built for: free, no credit card where possible.

| Part | Host |
|---|---|
| Frontend | Cloudflare Workers / Pages |
| Django backend | Render (web service) |
| Node streaming API | Render (web service) |
| Database | Neon (Postgres) |
| Keep-alive pings | UptimeRobot |

**1. Database.** Create a Neon project and copy the connection string into `DATABASE_URL`.

**2. Django backend** on Render. Set the environment variables above, then:
```bash
# Build command
pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate
# Start command
gunicorn config.wsgi --bind 0.0.0.0:$PORT --workers 3 --timeout 120
```
Run `python manage.py createsuperuser` once from Render's shell to use `/admin`.

**3. Node API** on Render:
```bash
# Build command
npm install
# Start command
node server.js
```
Set `ANIVEXA_API_URL` on the Django service to this service's URL.

**4. Frontend.**
```bash
cd frontend
npm install
npm run build
```
Set `VITE_API_URL` to your Django URL plus `/api` (see `frontend/.env.production`) and deploy the `dist/` folder. The project includes `wrangler.jsonc` configured for single-page-app routing.

**5. Check it.** Open `https://<your-backend>/health` (expect `{"status": "ok"}`) and `https://<your-backend>/api/home/` (expect JSON). Then register an account and confirm it appears in `/admin`.

### Keeping free services awake

Render's free web services sleep after about 15 minutes without traffic, and waking takes 30–50 seconds. Neon also pauses idle databases. To avoid slow first loads:

1. Create an HTTP monitor on [UptimeRobot](https://uptimerobot.com) (free) for each service, every 5 minutes:
   - `https://<your-backend>.onrender.com/health`
   - `https://<your-node-api>.onrender.com/health`
2. Use plain `/health` for pings. It touches no database, so it will not wake Neon. Use `/health?db=1` only when you want to test the database.

Render's free plan gives about 750 instance-hours a month shared across services. One service awake all month uses about 744 hours, so two services pinged around the clock will run out. Options: ping only during the hours people use the site (cron-job.org supports time windows), keep only one service awake, or move one service to another host or a paid plan.

## Troubleshooting

| Symptom | Likely cause and fix |
|---|---|
| First page load takes 30–60 s | Render free service was asleep. Set up the keep-alive pings above. |
| "Couldn't reach the streaming API" or "waking up or busy (HTTP 429)" | The Node service is waking up or limiting requests. Wait a minute and retry. Check `ANIVEXA_API_URL` points at the Node service and that its `/health` returns `ok`. |
| A source fails for every episode | Source sites change or block hosting IPs often. Remove it from `PROVIDERS` in `backend/streaming/services.py`, or move it to the end of the list. |
| Player keeps picking a broken source | The player remembers your last chosen source in the browser. Pick a working one in the source menu, or run `localStorage.removeItem("aniraga.source")` in the browser console. |
| `pip install` fails with "Could not find a version" | Use `pip install -r requirements.txt` (with `-r`, and the file is inside `backend/`). |
| `/admin` login fails over https | Add your backend URL to `CSRF_TRUSTED_ORIGINS`. |
| Blank page or CORS errors in the browser | Add the frontend URL to `CORS_ALLOWED_ORIGINS` on the backend. |

### Choosing and ordering sources

Sources are listed in `PROVIDERS` in `backend/streaming/services.py`. The first entry is tried first, and the player falls back down the list. Put the sources that work best for you at the top, and remove ones that keep failing. The `FAST` list controls which sources are waited on before the episode list is returned; the rest load in parallel without blocking it.

## Things to know

- Streams come from third-party sites through the streaming API. They change often, so individual sources will break from time to time; the automatic fallback exists for that reason.
- AnimeOnsen is left out of the player because it only serves DASH, which the web player does not play.
- Back up your Postgres database. User accounts, lists and comments live only there.
- Before making the site public, check the copyright and DMCA rules that apply where you host it and where your viewers are. The site does not store video files on its own servers.
