---
stage: implement
bolt: 004-admin-ui
created: 2026-04-26T18:33:56Z
---

## Implementation Walkthrough: 004-admin-ui

### Summary

Built a new frontend scaffold for the protected Natyarasa admin dashboard. The UI includes login, session gating, responsive navigation, dashboard summaries, management workflows for school operations and payment records, and portable deployment artifacts for local containers and Kubernetes.

### Structure Overview

The frontend is isolated under `frontend/` as a Next.js TypeScript application. It uses App Router pages, a small typed API client, local CSS for the admin visual system, and package scripts for development, build, linting, and tests.

### Completed Work

- [x] `frontend/package.json` - Defines the frontend app dependencies and scripts.
- [x] `frontend/next.config.js` - Proxies `/api/*` frontend requests to the FastAPI backend.
- [x] `frontend/tsconfig.json` - Configures strict TypeScript for the frontend app.
- [x] `frontend/.eslintrc.json` - Configures Next.js lint rules.
- [x] `frontend/vitest.config.ts` - Configures the frontend test runner.
- [x] `frontend/test/setup.ts` - Sets up DOM assertions for frontend tests.
- [x] `frontend/app/layout.tsx` - Defines app metadata and global layout.
- [x] `frontend/app/page.tsx` - Redirects root access to the admin experience.
- [x] `frontend/app/login/page.tsx` - Implements admin sign-in against the auth API.
- [x] `frontend/app/admin/page.tsx` - Implements the protected dashboard, navigation, summaries, and management screens.
- [x] `frontend/app/styles.css` - Defines the responsive admin visual system and component styling.
- [x] `frontend/lib/api.ts` - Provides typed API helpers and backend response types.
- [x] `package.json` - Adds repo-root convenience scripts for frontend development, build, lint, and tests.
- [x] `requirements.txt` - Defines backend runtime dependencies for containers.
- [x] `requirements-dev.txt` - Defines backend development and test dependencies.
- [x] `backend/Dockerfile` - Defines the backend container image.
- [x] `frontend/Dockerfile` - Defines the frontend container image.
- [x] `docker-compose.yml` - Defines a local PostgreSQL, backend, and frontend container stack.
- [x] `.dockerignore` - Excludes local artifacts from container build context.
- [x] `frontend/.dockerignore` - Excludes frontend build and environment artifacts.
- [x] `.env.example` - Documents local backend environment variables.
- [x] `frontend/.env.local.example` - Documents local frontend environment variables.
- [x] `helm/natyarasa/` - Provides the Helm chart for automated Kubernetes deployment.
- [x] `scripts/deploy-helm.sh` - Provides a CI-friendly Helm deployment wrapper.
- [x] `.github/workflows/deploy-helm.example.yml` - Provides an example image build and Helm deployment workflow.
- [x] `README.md` - Documents local, Docker Compose, Kubernetes, GKE, EKS, and AKS deployment workflows.

### Key Decisions

- **Dedicated `frontend/` app**: The repo had no frontend scaffold, so the UI was isolated under `frontend/` instead of mixing app files into the backend project.
- **Same-origin API proxy**: Next.js rewrites `/api/*` to the FastAPI backend so browser requests can include the admin session cookie cleanly.
- **Single protected admin surface**: The first usable screen is the admin dashboard after session validation, with login as the unauthenticated gate.
- **Local component patterns**: Tables, forms, summary cards, alerts, and navigation are implemented locally to keep the MVP small and task-focused.
- **Responsive table-to-card behavior**: Management tables collapse into labeled row cards on narrow screens to avoid overlapping text and controls.
- **Helm-based Kubernetes deployment**: Kubernetes objects are managed through the Helm chart so local clusters, GKE, EKS, and AKS use the same automated install and upgrade path.

### Deviations from Plan

Dependency installation and frontend tool execution could not be completed in this environment because `node` and `bun` are not installed. The source files, package metadata, Dockerfiles, Helm chart, deployment wrapper, and README instructions were created, but frontend package lock generation and frontend build/lint/test execution are deferred until a JavaScript runtime is available.

### Dependencies Added

- [x] `next` - Frontend framework for the admin app.
- [x] `react` - UI runtime.
- [x] `react-dom` - React DOM renderer.
- [x] `lucide-react` - Icons for navigation and actions.
- [x] `typescript` - Type checking.
- [x] `eslint` - Frontend linting.
- [x] `eslint-config-next` - Next.js lint rules.
- [x] `vitest` - Frontend test runner.
- [x] `jsdom` - DOM environment for component tests.
- [x] `@testing-library/react` - Component testing utilities.
- [x] `@testing-library/jest-dom` - DOM assertions.
- [x] `@testing-library/user-event` - User interaction testing utilities.

### Developer Notes

Install dependencies from the repo root with `npm install --prefix frontend` or the equivalent Bun command once Node/Bun is available. Start the backend on port `8000`, then run the frontend with `npm run frontend:dev`; set `NEXT_PUBLIC_API_BASE_URL` if the backend uses another URL.
