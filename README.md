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
- Node.js 20 or newer for the frontend.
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
npm install --prefix frontend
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

## Public Local Exposure

Docker Compose now starts the full local public stack by default:

- `frontend` on local-only `127.0.0.1:3000`
- `backend` on local-only `127.0.0.1:8000`
- `postgres` on local-only `127.0.0.1:5432`
- `caddy` on public ports `80` and `443` for `natyarasa.co.uk`
- `ngrok` as a mandatory tunnel for temporary external access

Your DNS `A` records for `@` and `www` should point to your home public IP. That means `natyarasa.co.uk` is served through Caddy, not through the ngrok URL. ngrok is still useful as an independent temporary public tunnel and traffic inspector.

Create a public environment file:

```bash
cp .env.public.example .env.public
```

Edit `.env.public`:

```text
DOMAIN=natyarasa.co.uk
ACME_EMAIL=your-email@natyarasa.co.uk
NGROK_AUTHTOKEN=your-ngrok-authtoken
NATYARASA_AUTH_COOKIE_SECURE=true
```

Start the full stack:

```bash
docker compose --env-file .env.public up -d --build
```

`NGROK_AUTHTOKEN` is required. Compose will stop with a configuration error if it is missing because ngrok is part of the mandatory public stack.

Open the public domain after DNS and router forwarding are ready:

```text
https://natyarasa.co.uk
https://www.natyarasa.co.uk
```

View the ngrok forwarding URL:

```bash
docker compose logs -f ngrok
```

You can also inspect tunnel traffic locally:

```text
http://localhost:4040
```

Check Caddy certificate/proxy logs:

```bash
docker compose logs -f caddy
```

Security notes:

- Change the default admin password before exposing the app publicly.
- Keep `NATYARASA_AUTH_COOKIE_SECURE=true` for public HTTPS deployment so admin session cookies are only sent over HTTPS.
- Do not expose local development data if it contains real student details.
- Do not expose the backend or database directly; public traffic should enter through Caddy on ports `80` and `443`.
- ngrok is for temporary public access and demos unless you intentionally configure a reserved domain/edge.
- If Caddy logs show `Timeout during connect`, DNS is resolving but external traffic is not reaching this machine. Check router forwarding for TCP `80` and `443`, macOS firewall, ISP restrictions, and that Docker is running on the forwarded LAN host.

## Expose natyarasa.co.uk From Home IP

Your public home IP is the external IP address assigned by your ISP:

```text
YOUR_HOME_PUBLIC_IP
```

Your domain is:

```text
natyarasa.co.uk
```

This repo includes Caddy as the default public reverse proxy. It serves the frontend on ports `80` and `443`, redirects HTTP to HTTPS, adds security headers, and automatically requests HTTPS certificates when DNS and router forwarding are correct.

### 1. Configure DNS

At the registrar/DNS provider for `natyarasa.co.uk`, create these records:

```text
Type  Name  Value
A     @     YOUR_HOME_PUBLIC_IP
A     www   YOUR_HOME_PUBLIC_IP
```

DNS propagation can take minutes to hours.

### 2. Configure Router Port Forwarding

On your home router, forward:

```text
External TCP 80  -> this machine TCP 80
External TCP 443 -> this machine TCP 443
```

The target machine must be the machine running Docker Compose. Give it a static LAN IP or DHCP reservation so the forwarding does not break.

### 3. Configure Public Environment

Create:

```bash
cp .env.public.example .env.public
```

Edit `.env.public`:

```text
DOMAIN=natyarasa.co.uk
ACME_EMAIL=your-email@natyarasa.co.uk
NGROK_AUTHTOKEN=your-ngrok-authtoken
NATYARASA_AUTH_COOKIE_SECURE=true
POSTGRES_PASSWORD=your-local-postgres-password
NATYARASA_BOOTSTRAP_ADMIN_EMAIL=your-admin-email
NATYARASA_BOOTSTRAP_ADMIN_PASSWORD=your-strong-admin-password
```

### 4. Start the Public Stack

Run:

```bash
docker compose --env-file .env.public up -d --build
```

Open:

```text
https://natyarasa.co.uk
https://www.natyarasa.co.uk
```

Check logs:

```bash
docker compose logs -f caddy
```

Stop public exposure:

```bash
docker compose stop caddy ngrok
```

### 5. Public Exposure Checklist

Before exposing the app publicly:

- Use a strong `NATYARASA_BOOTSTRAP_ADMIN_PASSWORD`.
- Use a fresh database or remove test enquiries/students.
- Keep Docker running on a reliable machine.
- Confirm your ISP allows inbound ports `80` and `443`.
- Confirm your public IP has not changed. If it changes, update the DNS `A` records.
- Do not expose the backend port `8000` publicly; public traffic should enter through Caddy on `80/443`.
- If Let’s Encrypt reports `Timeout during connect`, the domain is pointed at your public IP but ports `80`/`443` are not reachable from outside your home network yet.

## Domain Notes for Managed or Tunnel Deployments

For quick public testing, use the ngrok URL from the `ngrok` logs.

For longer-term non-home hosting, use the Helm chart on a Kubernetes platform and point `natyarasa.co.uk` to that ingress/load balancer.

For ngrok custom domains:

   - Configure the domain in your ngrok account if your plan supports it.
   - Point DNS as instructed by ngrok.
   - Start ngrok with that reserved/custom domain.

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
npm install --save-dev wrangler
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

Frontend environment variables:

- `NATYARASA_FRONTEND_API_BASE_URL` - backend base URL used by the runtime frontend API proxy.

## Production Notes

- Set `NATYARASA_AUTH_COOKIE_SECURE=true` when serving over HTTPS.
- Use Kubernetes Secrets or your cloud provider secret manager integration for database credentials.
- Keep `migrations.enabled=true` so Helm runs `alembic upgrade head` during install and upgrade.
- Use managed PostgreSQL for production-like environments when available.
- Configure Ingress TLS through your chosen ingress controller or cloud load balancer.
- Do not expose the backend service publicly unless required; the frontend can proxy `/api/*` internally.
