# Natyarasa School Platform

Natyarasa School Platform is a FastAPI and Next.js application for Natyarasa School of Arts. It includes a public school website and a protected admin dashboard for managing dance school operations: admin login, students, teachers, classes, programs, dance options, payment options, payment periods, and student payment statuses.

## Repository Layout

- `backend/` - FastAPI application, SQLAlchemy models, Alembic migrations, backend tests.
- `frontend/` - Next.js public website and admin UI.
- `helm/natyarasa/` - Helm chart for Kubernetes deployment automation.
- `docker-compose.yml` - Local container stack with PostgreSQL, backend, and frontend.
- `memory-bank/` - project planning and construction artifacts.

## Prerequisites

- Python 3.11 or newer.
- Node.js 24 (LTS) for the frontend; Node 20 no longer gets security fixes.
- Docker for container builds.
- Docker Compose for local container orchestration.
- `kubectl` and Helm 3 for Kubernetes deployment.
- A PostgreSQL-compatible database for production-like deployments.

## Quick Start

Run the complete local application:

```bash
docker compose up --build
```

Open:

```text
http://localhost:3000
```

Admin/director login:

```text
http://localhost:3000/login
```

Local admin credentials are created from your ignored `.env` or `.env.public` file:

```text
Email: value of NATYARASA_BOOTSTRAP_ADMIN_EMAIL
Password: value of NATYARASA_BOOTSTRAP_ADMIN_PASSWORD
```

Change those credentials before exposing the app outside your machine.

## Local Development Without Containers

1. Create and activate a Python virtual environment.

```bash
python -m venv .venv
source .venv/bin/activate
```

2. Install backend dependencies.

```bash
pip install -r requirements-dev.txt
```

3. Create a local environment file.

```bash
cp .env.example .env
```

4. Run migrations.

```bash
alembic upgrade head
```

5. Start the backend.

```bash
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```

6. Install frontend dependencies.

```bash
npm ci --prefix frontend
```

7. Create the frontend environment file.

```bash
cp frontend/.env.local.example frontend/.env.local
```

8. Start the frontend.

```bash
npm run frontend:dev
```

9. Open the public website.

```text
http://localhost:3000
```

Admin/director login:

```text
http://localhost:3000/login
```

## Local Development With Docker Compose

Docker Compose starts PostgreSQL, runs backend migrations, starts FastAPI, and starts the Next.js frontend.

```bash
docker compose up --build
```

Open the public website:

```text
http://localhost:3000
```

Admin/director login:

```text
http://localhost:3000/login
```

Local Docker Compose login:

```text
Email: value of NATYARASA_BOOTSTRAP_ADMIN_EMAIL
Password: value of NATYARASA_BOOTSTRAP_ADMIN_PASSWORD
```

These credentials are created by the backend container when the local database starts empty. Set `NATYARASA_BOOTSTRAP_ADMIN_EMAIL`, `NATYARASA_BOOTSTRAP_ADMIN_PASSWORD`, and `NATYARASA_BOOTSTRAP_ADMIN_DISPLAY_NAME` in your ignored local env file before first startup.

Backend health check:

```text
http://localhost:8000/healthz
```

Stop the stack:

```bash
docker compose down
```

Remove local PostgreSQL data:

```bash
docker compose down -v
```

## Website Content and Images

Most public website text is centralized in:

```text
frontend/lib/site-content.ts
```

Update that file for the school name, hero text, class list, curriculum, performance list, and contact details.

To add real Natyarasa images:

1. Place image files in:

```text
frontend/public/images/
```

2. Reference them from `frontend/lib/site-content.ts`.

Example:

```ts
heroImage: {
  alt: "Natyarasa students performing Bharatanatyam",
  credit: "Natyarasa School of Arts",
  creditUrl: "https://natyarasa.co.uk",
  src: "/images/hero.jpg",
}
```

Recommended image sizes:

- Hero and About images: between `2000` and `3000` pixels wide. Do not use camera originals:
  a 6720px, 8 MB file takes the server about eight seconds to resize, so the photo appears late.
- Gallery and performance images: about `1600` pixels on the long edge.
- Use `.jpg` for photos or `.webp` if available.

Photos are resized once, at build time, not on request. `npm run build` and `npm run dev`
first run `npm run images` (`frontend/scripts/generate-images.mjs`), which writes every photo in
`public/images/` and `public/performances/` at eight widths to `public/generated/`. That folder
is build output: it is git-ignored and recreated inside the Docker image. The widths are set
in `frontend/lib/image-config.json`. After adding or replacing a photo, rebuild the frontend.

Do not switch `images.loader` in `frontend/next.config.js` back to the default on Next.js 14.
Its on-request optimiser (`/_next/image`) has a bug: if a browser abandons a request while a
size is being generated for the first time, that size hangs for every later visitor until the
server restarts.

Every `gallery` and `performancePhotos` entry needs the file's real `width` and `height`. The
page shapes each photo frame from them so group photos are shown whole. `npm test` fails if a
value does not match the file.

Featured videos are listed with `youtubeVideo("<video id>", "<title>", "<description>")`. Use
the public video ID (the part after `watch?v=`), never a YouTube Studio address, and make sure
the video is Public or Unlisted on YouTube. A private video shows visitors a grey placeholder
and a dead link.

Everything in `frontend/public/` is served to anyone who knows the address, whether or not a
page links to it. Keep only photos that are meant to be published in that folder. Camera
originals and photos still to choose from live in `photo-originals/` at the top of the
repository, which is never served and is left out of the Docker images. To publish one, save a
web-sized copy into `frontend/public/images/` or `frontend/public/performances/`. `npm test`
fails if an image over 2 MB is placed in `frontend/public/`.

## Privacy, Cookies and UK Compliance

The public site carries the information UK law requires:

- `/privacy` - privacy notice (UK GDPR Articles 13 and 14, and the data protection complaints
  process required since June 2026 by the Data (Use and Access) Act 2025).
- `/cookies` - the cookies the site uses (PECR regulation 6).
- The footer on every page links to both and shows the business name and contact email.
- The enquiry form states how the details are used before they are sent.

The identity details shown on those pages live in the `legal` block of
`frontend/lib/site-content.ts`: the postal address (required on a business website by the
Electronic Commerce Regulations 2002), the optional ICO registration number and the enquiry
retention period. The address and ICO number stay hidden while they are empty.

There is no cookie consent banner because none is needed: the public pages set no cookies, and
the two sign-in cookies are strictly necessary. That changes as soon as anything non-essential
is added, for example analytics, advertising pixels, embedded YouTube players, social media
widgets or web fonts loaded from another company. Before adding one:

1. add a consent prompt that loads it only after the visitor agrees, and
2. update `/cookies` and `/privacy`.

Keep `/cookies` in step with the backend: a test compares the cookie names on that page with
`backend/app/core/config.py`.

### Retention and deletion requests

- The `worker` service deletes enquiries that did not lead to joining (status other than *Joined*) 12 months after they were last updated, matching the privacy page. Keep `ENQUIRY_RETENTION_DAYS` in `backend/app/domains/school_operations/retention.py` in step with `enquiryRetentionMonths` in `frontend/lib/site-content.ts`.
- To handle a deletion request, find the record's id, then erase it:

```sh
docker compose --env-file .env.public exec postgres psql -U natyarasa -c \
  "select id, first_name, last_name, contact_email from students where contact_email = 'parent@example.com'"
docker compose --env-file .env.public exec backend \
  python -m backend.app.domains.school_operations.retention erase-student <id>
```

  Use `class_enquiries` and `erase-enquiry` for an enquiry. Erasing a student removes their names, contact details, notes, portal login, messages, consent forms and registration records, and archives them. Attendance marks stay but their notes are cleared. Payment records stay, including their notes and change history, because payments must be kept for tax, so keep personal details out of payment notes. Nightly backups keep the old record until they age out after `BACKUP_KEEP_DAYS` days, so say so when you reply to the person.

## Public Exposure With Cloudflare Tunnel

`natyarasa.co.uk` is published through a Cloudflare Tunnel. The `cloudflared` container makes an outbound connection to Cloudflare and passes requests to Caddy on the Compose network, so:

- the router needs no port forwarding and the host publishes nothing on ports `80` or `443`
- the home IP address is not in DNS and can change freely
- the site keeps working on any network, as long as the machine is awake and online

Cloudflare terminates HTTPS at its edge. Caddy receives plain HTTP from `cloudflared`, redirects the apex domain to `www`, adds security headers and proxies to the frontend.

The public services sit behind the `public` Compose profile, which `.env.public` switches on with `COMPOSE_PROFILES=public`. Plain `docker compose up` starts only `postgres`, `backend` and `frontend`.

### 1. Create the Tunnel

In the Cloudflare dashboard:

1. Go to **Networking > Tunnels** and select **Create Tunnel**.
2. Name it (for example `natyarasa-home`) and select **Create Tunnel**.
3. The install command shown contains the tunnel token: a long string starting with `eyJ`. Copy only that string. Do not run the command; Compose runs `cloudflared` for you.

### 2. Configure the Public Environment

```bash
cp .env.public.example .env.public
```

Edit `.env.public` and set at least:

```text
COMPOSE_PROFILES=public
CLOUDFLARE_TUNNEL_TOKEN=the-token-from-step-1
POSTGRES_PASSWORD=your-local-postgres-password
NATYARASA_BOOTSTRAP_ADMIN_EMAIL=your-admin-email
NATYARASA_BOOTSTRAP_ADMIN_PASSWORD=your-strong-admin-password
```

`.env.public` is ignored by Git. Treat the tunnel token like a password: anyone who has it can serve traffic for the tunnel's hostnames.

### 3. Start the Public Stack

Pass the env file on every Compose command; the compose file refuses to load without its required values.

```bash
docker compose --env-file .env.public up -d --build
docker compose --env-file .env.public ps
```

Confirm the tunnel connected:

```bash
docker compose --env-file .env.public logs cloudflared
```

The tunnel should show as `Healthy` on the Cloudflare **Tunnels** page.

### 4. Route the Domain to the Tunnel

First remove any existing `A`, `AAAA` or `CNAME` records for `@` and `www` under **DNS > Records**; a route cannot be added while a record with the same name exists. Leave the `MX` and `TXT` records used by Email Routing alone.

Then, on the tunnel's **Routes** tab, select **Add route > Published application** twice:

```text
Hostname                 Service URL
natyarasa.co.uk          http://caddy:80
www.natyarasa.co.uk      http://caddy:80
```

Cloudflare creates the DNS records for both hostnames. Open:

```text
https://www.natyarasa.co.uk
```

If the router still forwards ports `80` and `443` from an earlier setup, delete those rules.

### Operating Notes

- All services restart automatically when Docker starts, so the site comes back after a reboot once Docker is running.
- The database is backed up every night; see [Backups](#backups). Never run `docker compose down -v` on the live machine: it deletes the database.
- Check Caddy locally, without the tunnel, at `http://localhost:8080`.
- Stop public exposure but keep the app running: `docker compose --env-file .env.public stop cloudflared caddy`.
- If `cloudflared` keeps restarting, `CLOUDFLARE_TUNNEL_TOKEN` is empty or wrong. Compose cannot enforce it, because a required value would also break plain `docker compose up`.
- Use a strong `NATYARASA_BOOTSTRAP_ADMIN_PASSWORD`, and keep `NATYARASA_AUTH_COOKIE_SECURE=true` so admin session cookies are only sent over HTTPS.
- Use a fresh database or remove test enquiries and students before going public.
- Do not expose the backend or database directly; public traffic should enter through the tunnel and Caddy.

## Email and WhatsApp messages

Announcements, class reminders and student portal invites are created from the admin **Reminders** and **Students** screens and land in the **Reminder outbox**.

- **Email** is sent by the `worker` service within a minute, or at the scheduled time. The outbox shows each message as *Waiting to send*, *Sent* or *Failed*.
- **WhatsApp** is sent by hand. Sending it automatically would need Meta business verification, approved templates and per-message fees. In the outbox, select **Open** to start WhatsApp with the message filled in, press send, then select **Mark sent**. UK numbers without a country code are treated as +44.
- Consent-form notices and enquiry follow-up notes show as *Not sent (manual)*: they are reminders for the school, not messages that go out.

### Set up email sending (Cloudflare Email Service)

1. In the Cloudflare dashboard, turn on Email Sending for natyarasa.co.uk. Sending to any address (not just addresses verified in your account) needs the Workers Paid plan.
2. Create an API token with the **Email Sending: Edit** permission.
3. In `.env.public`, set `NATYARASA_SMTP_HOST=smtp.mx.cloudflare.net`, `NATYARASA_SMTP_PORT=465`, `NATYARASA_SMTP_USERNAME=api_token`, `NATYARASA_SMTP_PASSWORD=<the token>` and `NATYARASA_SMTP_FROM` (an address on natyarasa.co.uk).
4. `docker compose --env-file .env.public up -d --build`, then `docker compose --env-file .env.public logs --tail 5 worker` should say `sending queued emails every 60s`.

Any other SMTP provider works the same way; ports other than 465 use STARTTLS. If the server is down or the password is wrong, emails stay queued and are retried every minute; the worker log shows why.

## Website chat assistant

The home page has an **Ask a question** chat. It answers from the school's public information only: the courses, terms, holidays, fee note, FAQs, teacher details and contact details in `frontend/lib/site-content.ts`, the same content the page shows. For anything else (class times, venue, prices, ages) it says it doesn't know and points to the enquiry form, email, phone or WhatsApp. To teach it more, add the facts to `site-content.ts`, for example as new FAQs, and rebuild.

- **Model:** Claude Haiku 5.5 through the Claude API, called from the Next.js server (`frontend/app/api/chat/route.ts`, `frontend/lib/chat.ts`). The API key never reaches the browser.
- **Privacy:** chats are not stored. The browser sends the visible conversation with each question, and the server logs only status codes. Anthropic deletes API inputs and outputs within 30 days (see the privacy page's "When you use the chat assistant" section).
- **Limits:** 20 messages per visitor per 10 minutes and 300 messages a day in total. Each message costs a small fraction of a penny, so the daily cap keeps the worst case to roughly 20p a day.
- **Switch on:** create an API key in the Claude Console (console.anthropic.com), ideally in a workspace with a monthly spend limit. Put it in `.env.public` as `ANTHROPIC_API_KEY=...`, then run `docker compose --env-file .env.public up -d --build`. The button appears on the next page load.
- **Switch off:** empty `ANTHROPIC_API_KEY` and run the same command. The button disappears.
- If the Claude API fails or a limit is reached, visitors are told to use the enquiry form or email. `docker compose --env-file .env.public logs frontend | grep "Chat assistant"` shows why, for example `401 authentication_error` for a wrong key, or a 400 about the credit balance when the Claude Console account has no credit.

## Backups

The `backup` service dumps the whole database when it starts and then every 24 hours, into `BACKUP_DIR` (`./backups` by default), and keeps `BACKUP_KEEP_DAYS` days (30 by default). Each file is a `pg_dump` custom-format dump named `natyarasa-YYYYmmdd-HHMMSS.dump` (UTC), readable only by your user. A failed dump writes nothing and never deletes older backups.

The database itself lives in the `postgres-data` Docker volume. It survives restarts, rebuilds and `docker compose down`, but **not** `docker compose down -v`, a Docker Desktop reset or uninstall, or losing the Mac. That is what the dumps are for.

- **Take a backup now:** `docker compose --env-file .env.public restart backup`, then `docker compose --env-file .env.public logs --tail 1 backup` should say `Backup written`.
- **Keep a copy off the Mac:** files in `./backups` protect against mistakes, not against losing the Mac. Set `BACKUP_DIR` to a folder that is copied elsewhere, such as one Time Machine backs up to an external drive. The dumps contain children's records and password hashes, so keep them somewhere only you control (FileVault keeps the Mac's own copy encrypted).
- **Check it is working:** the newest file in the backup folder should be less than a day old.

### Restore a backup

```sh
docker compose --env-file .env.public stop backend worker frontend
docker compose --env-file .env.public exec -T postgres \
  pg_restore -U natyarasa -d natyarasa --clean --if-exists --no-owner \
  < backups/natyarasa-YYYYmmdd-HHMMSS.dump
docker compose --env-file .env.public start backend worker frontend
```

### Move the site to another Mac

1. On the old Mac, take a final backup (above), then stop everything with `docker compose --env-file .env.public down`. Do **not** add `-v`. Stop the old Mac before the new one starts, so the tunnel never sends visitors to two databases.
2. Copy the newest dump and `.env.public` to the new Mac (AirDrop or a USB drive; not email).
3. On the new Mac, in the cloned repository: `docker compose --env-file .env.public up -d postgres`, restore the dump with the `pg_restore` command above, then `docker compose --env-file .env.public up -d --build`.

## Domain Notes for Managed Deployments

For longer-term non-home hosting, use the Helm chart on a Kubernetes platform and point `natyarasa.co.uk` to that ingress/load balancer.

Avoid pointing public DNS straight to port `3000`; put Caddy, another TLS reverse proxy, Kubernetes ingress, or a managed tunnel in front of the app.

## Cloudflare Email Routing

Cloudflare Email Routing should process:

```text
info@natyarasa.co.uk
```

and send the notification through the Cloudflare Email Service binding to:

```text
enquiries.natyarasa@outlook.com
```

This repo includes a Cloudflare Email Worker at:

```text
cloudflare/email-routing/
```

Deploy it with Wrangler:

```bash
npm ci
npx wrangler login
npx wrangler deploy --config cloudflare/email-routing/wrangler.jsonc
```

Then configure Cloudflare dashboard:

```text
Email > Email Routing > Routes
```

Create or update this route:

```text
info@natyarasa.co.uk -> Send to Worker -> natyarasa-email-routing
```

Make sure `enquiries.natyarasa@outlook.com` is verified as a destination address in Cloudflare Email Routing. The Worker rejects any other accidental recipient address instead of sending it.

## Backend Commands

Run tests:

```bash
python -m pytest backend/tests
```

Run lint:

```bash
python -m ruff check backend/app backend/tests
```

Run migrations:

```bash
alembic upgrade head
```

## Frontend Commands

Run development server:

```bash
npm run frontend:dev
```

Build:

```bash
npm run frontend:build
```

Lint:

```bash
npm run frontend:lint
```

Test:

```bash
npm run frontend:test
```

## Container Images

Build backend image:

```bash
docker build -f backend/Dockerfile -t natyarasa-backend:local .
```

Build frontend image:

```bash
docker build -f frontend/Dockerfile -t natyarasa-frontend:local .
```

The frontend container reads `NATYARASA_FRONTEND_API_BASE_URL` and proxies `/api/*` to that backend URL at runtime. In Kubernetes, the Helm chart defaults to the in-cluster backend service URL.

## Helm Deployment

Use Helm for Kubernetes deployment. The chart is in `helm/natyarasa` and supports local clusters, GKE, EKS, AKS, optional in-cluster PostgreSQL, external managed PostgreSQL, ingress, migration hooks, image overrides, and existing secrets.

Render manifests without installing:

```bash
helm template natyarasa helm/natyarasa --namespace natyarasa --values helm/natyarasa/values-local.yaml
```

Install or upgrade on a local cluster with in-cluster PostgreSQL:

```bash
helm upgrade --install natyarasa helm/natyarasa \
  --namespace natyarasa \
  --create-namespace \
  --values helm/natyarasa/values-local.yaml
```

If you are using locally built images in `kind`, load them first:

```bash
docker build -f backend/Dockerfile -t natyarasa-backend:local .
docker build -f frontend/Dockerfile -t natyarasa-frontend:local .
kind load docker-image natyarasa-backend:local
kind load docker-image natyarasa-frontend:local
```

Deploy using the automation wrapper:

```bash
RELEASE_NAME=natyarasa \
NAMESPACE=natyarasa \
VALUES_FILE=helm/natyarasa/values-managed.yaml \
BACKEND_IMAGE_REPOSITORY=ghcr.io/your-org/natyarasa-backend \
FRONTEND_IMAGE_REPOSITORY=ghcr.io/your-org/natyarasa-frontend \
IMAGE_TAG=latest \
sh scripts/deploy-helm.sh \
  --set database.externalUrl="postgresql+psycopg://USER:PASSWORD@HOST:5432/DB"
```

Wait for rollout:

```bash
kubectl -n natyarasa rollout status deployment/natyarasa-backend
kubectl -n natyarasa rollout status deployment/natyarasa-frontend
```

Access with port-forwarding if ingress is disabled:

```bash
kubectl -n natyarasa port-forward service/natyarasa-frontend 3000:3000
```

Open:

```text
http://localhost:3000
```

Admin/director login:

```text
http://localhost:3000/login
```

Uninstall:

```bash
helm uninstall natyarasa --namespace natyarasa
```

### Helm Values

Important values:

- `backend.image.repository`, `backend.image.tag` - backend image to deploy.
- `frontend.image.repository`, `frontend.image.tag` - frontend image to deploy.
- `postgresql.enabled` - set `true` for local in-cluster PostgreSQL, `false` for managed databases.
- `database.externalUrl` - SQLAlchemy PostgreSQL URL for managed PostgreSQL.
- `existingSecret.enabled` and `existingSecret.name` - use an externally managed Kubernetes Secret instead of Helm-rendered secrets.
- `ingress.enabled`, `ingress.host`, `ingress.className`, `ingress.tls` - ingress configuration.
- `migrations.enabled` - runs Alembic migrations as a Helm `post-install` and `pre-upgrade` hook.

For automated pipelines, prefer `existingSecret.enabled=true` and create the secret using your CI/CD or cloud secret integration before running Helm.

Example existing secret:

```bash
kubectl -n natyarasa create secret generic natyarasa-secrets \
  --from-literal=NATYARASA_DATABASE_URL="postgresql+psycopg://USER:PASSWORD@HOST:5432/DB" \
  --dry-run=client -o yaml | kubectl apply -f -
```

Then deploy:

```bash
helm upgrade --install natyarasa helm/natyarasa \
  --namespace natyarasa \
  --create-namespace \
  --values helm/natyarasa/values-managed.yaml \
  --set existingSecret.enabled=true \
  --set existingSecret.name=natyarasa-secrets
```

## GKE Deployment Notes

1. Build and push images to Artifact Registry.

```bash
gcloud auth configure-docker REGION-docker.pkg.dev
docker build -f backend/Dockerfile -t REGION-docker.pkg.dev/PROJECT/REPOSITORY/natyarasa-backend:TAG .
docker build -f frontend/Dockerfile -t REGION-docker.pkg.dev/PROJECT/REPOSITORY/natyarasa-frontend:TAG .
docker push REGION-docker.pkg.dev/PROJECT/REPOSITORY/natyarasa-backend:TAG
docker push REGION-docker.pkg.dev/PROJECT/REPOSITORY/natyarasa-frontend:TAG
```

2. Create or connect to a GKE cluster.

```bash
gcloud container clusters get-credentials CLUSTER_NAME --region REGION --project PROJECT
```

3. Use Cloud SQL for PostgreSQL or `postgresql.enabled=true` for non-production tests.

For Cloud SQL, set `NATYARASA_DATABASE_URL` in the Kubernetes secret to the Cloud SQL connection path you expose to the cluster. Use your preferred Cloud SQL Auth Proxy, private IP, or connector pattern.

4. Deploy with Helm.

```bash
RELEASE_NAME=natyarasa \
NAMESPACE=natyarasa \
VALUES_FILE=helm/natyarasa/values-managed.yaml \
BACKEND_IMAGE_REPOSITORY=REGION-docker.pkg.dev/PROJECT/REPOSITORY/natyarasa-backend \
FRONTEND_IMAGE_REPOSITORY=REGION-docker.pkg.dev/PROJECT/REPOSITORY/natyarasa-frontend \
IMAGE_TAG=TAG \
sh scripts/deploy-helm.sh \
  --set database.externalUrl="POSTGRESQL_CONNECTION_URL" \
  --set ingress.host="YOUR_HOSTNAME"
```

## EKS Deployment Notes

1. Build and push images to Amazon ECR.

```bash
aws ecr get-login-password --region REGION | docker login --username AWS --password-stdin ACCOUNT_ID.dkr.ecr.REGION.amazonaws.com
docker build -f backend/Dockerfile -t ACCOUNT_ID.dkr.ecr.REGION.amazonaws.com/natyarasa-backend:TAG .
docker build -f frontend/Dockerfile -t ACCOUNT_ID.dkr.ecr.REGION.amazonaws.com/natyarasa-frontend:TAG .
docker push ACCOUNT_ID.dkr.ecr.REGION.amazonaws.com/natyarasa-backend:TAG
docker push ACCOUNT_ID.dkr.ecr.REGION.amazonaws.com/natyarasa-frontend:TAG
```

2. Connect to your EKS cluster.

```bash
aws eks update-kubeconfig --region REGION --name CLUSTER_NAME
```

3. Use Amazon RDS for PostgreSQL or `postgresql.enabled=true` for non-production tests.

Set `NATYARASA_DATABASE_URL` in the Kubernetes secret to the RDS PostgreSQL connection string. Ensure the EKS worker nodes or pods can reach the RDS security group.

4. Deploy with Helm.

```bash
RELEASE_NAME=natyarasa \
NAMESPACE=natyarasa \
VALUES_FILE=helm/natyarasa/values-managed.yaml \
BACKEND_IMAGE_REPOSITORY=ACCOUNT_ID.dkr.ecr.REGION.amazonaws.com/natyarasa-backend \
FRONTEND_IMAGE_REPOSITORY=ACCOUNT_ID.dkr.ecr.REGION.amazonaws.com/natyarasa-frontend \
IMAGE_TAG=TAG \
sh scripts/deploy-helm.sh \
  --set database.externalUrl="POSTGRESQL_CONNECTION_URL" \
  --set ingress.host="YOUR_HOSTNAME"
```

## AKS Deployment Notes

1. Build and push images to Azure Container Registry.

```bash
az acr login --name ACR_NAME
docker build -f backend/Dockerfile -t ACR_NAME.azurecr.io/natyarasa-backend:TAG .
docker build -f frontend/Dockerfile -t ACR_NAME.azurecr.io/natyarasa-frontend:TAG .
docker push ACR_NAME.azurecr.io/natyarasa-backend:TAG
docker push ACR_NAME.azurecr.io/natyarasa-frontend:TAG
```

2. Connect to your AKS cluster.

```bash
az aks get-credentials --resource-group RESOURCE_GROUP --name CLUSTER_NAME
```

3. Attach or authorize AKS to pull from ACR if needed.

```bash
az aks update --resource-group RESOURCE_GROUP --name CLUSTER_NAME --attach-acr ACR_NAME
```

4. Use Azure Database for PostgreSQL or `postgresql.enabled=true` for non-production tests.

Set `NATYARASA_DATABASE_URL` in the Kubernetes secret to the Azure PostgreSQL connection string. Ensure AKS networking can reach the database.

5. Deploy with Helm.

```bash
RELEASE_NAME=natyarasa \
NAMESPACE=natyarasa \
VALUES_FILE=helm/natyarasa/values-managed.yaml \
BACKEND_IMAGE_REPOSITORY=ACR_NAME.azurecr.io/natyarasa-backend \
FRONTEND_IMAGE_REPOSITORY=ACR_NAME.azurecr.io/natyarasa-frontend \
IMAGE_TAG=TAG \
sh scripts/deploy-helm.sh \
  --set database.externalUrl="POSTGRESQL_CONNECTION_URL" \
  --set ingress.host="YOUR_HOSTNAME"
```

## Automated Deployment

Use `scripts/deploy-helm.sh` from CI/CD after building and pushing images. The script accepts standard Helm flags after its own environment configuration.

Required environment variables for a typical automated deployment:

- `RELEASE_NAME` - Helm release name, defaults to `natyarasa`.
- `NAMESPACE` - Kubernetes namespace, defaults to `natyarasa`.
- `VALUES_FILE` - values file, defaults to `helm/natyarasa/values-managed.yaml`.
- `BACKEND_IMAGE_REPOSITORY` - backend image repository.
- `FRONTEND_IMAGE_REPOSITORY` - frontend image repository.
- `IMAGE_TAG` - image tag to deploy.

Example:

```bash
RELEASE_NAME=natyarasa \
NAMESPACE=natyarasa \
BACKEND_IMAGE_REPOSITORY=ghcr.io/example/natyarasa-backend \
FRONTEND_IMAGE_REPOSITORY=ghcr.io/example/natyarasa-frontend \
IMAGE_TAG="$GIT_SHA" \
sh scripts/deploy-helm.sh \
  --set existingSecret.enabled=true \
  --set existingSecret.name=natyarasa-secrets \
  --set ingress.host=admin.example.com
```

An example GitHub Actions workflow is included at `.github/workflows/deploy-helm.example.yml`. It is intentionally named `.example.yml`; rename it to `deploy-helm.yml` after adding your cluster credentials and registry settings.

## Configuration Reference

Backend environment variables use the `NATYARASA_` prefix:

- `NATYARASA_DATABASE_URL` - SQLAlchemy database URL.
- `NATYARASA_AUTH_COOKIE_NAME` - admin session cookie name.
- `NATYARASA_AUTH_COOKIE_SECURE` - set to `true` behind HTTPS.
- `NATYARASA_AUTH_SESSION_TTL_SECONDS` - admin session lifetime.
- `NATYARASA_BOOTSTRAP_ADMIN_EMAIL` - optional admin email to create when bootstrapping a new local database.
- `NATYARASA_BOOTSTRAP_ADMIN_PASSWORD` - optional admin password used by the bootstrap command.
- `NATYARASA_BOOTSTRAP_ADMIN_DISPLAY_NAME` - optional display name for the bootstrap admin.
- `NATYARASA_SMTP_HOST`, `NATYARASA_SMTP_PORT`, `NATYARASA_SMTP_USERNAME`, `NATYARASA_SMTP_PASSWORD`, `NATYARASA_SMTP_FROM` - outgoing email; see [Email and WhatsApp messages](#email-and-whatsapp-messages). Emails stay queued while the host or from address is empty.

Frontend environment variables:

- `NATYARASA_FRONTEND_API_BASE_URL` - backend base URL used by the runtime frontend API proxy.
- `ANTHROPIC_API_KEY` - Claude API key for the home page chat assistant; empty keeps it switched off. See [Website chat assistant](#website-chat-assistant).

Docker Compose variables for public exposure, set in `.env.public`:

- `COMPOSE_PROFILES` - `public` starts Caddy and the Cloudflare Tunnel.
- `CLOUDFLARE_TUNNEL_TOKEN` - token of the Cloudflare Tunnel that serves the domain.
- `BACKUP_DIR` - folder on this machine for the nightly database dumps (default `./backups`).
- `BACKUP_KEEP_DAYS` - how many days of dumps to keep (default 30).

## Production Notes

- Set `NATYARASA_AUTH_COOKIE_SECURE=true` when serving over HTTPS.
- Use Kubernetes Secrets or your cloud provider secret manager integration for database credentials.
- Keep `migrations.enabled=true` so Helm runs `alembic upgrade head` during install and upgrade.
- Use managed PostgreSQL for production-like environments when available.
- Configure Ingress TLS through your chosen ingress controller or cloud load balancer.
- Do not expose the backend service publicly unless required; the frontend can proxy `/api/*` internally.

## Cloudflare Workers frontend

The root configuration deploys to `natyarasa-dance`, the Worker connected to GitHub.
Keep its WORKER_SELF_REFERENCE service name identical to the connected Worker name.
The separate `frontend/wrangler.jsonc` targets `natyarasa-dance-preview` for manual previews.

For Cloudflare Workers Builds, select the repository root, use Node 24, leave
the build command empty and set the deploy command to `npx wrangler deploy`.
The root `wrangler.jsonc` installs the frontend dependencies and builds OpenNext
before Wrangler bundles the Worker and assets. It defaults to email-only mode.
Run `npm ci` and `npx wrangler deploy --dry-run` at the root to check this locally.

For a manual deployment using the frontend configuration, follow these steps.

From the repository root, with Node 24 and access to the Cloudflare account, run

```sh
cd frontend
npm ci
npx wrangler login
NEXT_PUBLIC_EMAIL_ONLY=true npm run worker:build
npx wrangler deploy --dry-run
npx wrangler deploy
```

Email-only mode replaces the enquiry form with a mailto link. Visitors must send
the email in their mail app. The API proxy returns 503 in this build. Chat needs
an ANTHROPIC_API_KEY Worker secret and stays disabled without it.

For the full application keep FastAPI and PostgreSQL running separately.
Restore the tunnel or use a dedicated HTTPS origin serving /api paths. Verify
GET /api/public/school/enquiries returns FastAPI's 405 for the POST-only route.
Never point the proxy back to this Worker. Set NATYARASA_FRONTEND_API_BASE_URL
to the origin without /api in the Worker configuration under vars. Remove
NEXT_PUBLIC_EMAIL_ONLY from the build environment and run npm run worker:deploy.
Check enquiries and authenticated flows before changing any production routes.
