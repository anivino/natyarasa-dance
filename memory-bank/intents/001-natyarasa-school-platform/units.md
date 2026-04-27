# Units: 001-natyarasa-school-platform

## Unit Decomposition

### 001-auth-service

- **Purpose**: Provide simple admin authentication and route/session protection.
- **Unit Type**: backend
- **Default Bolt Type**: ddd-construction-bolt
- **Assigned Requirements**: FR-1
- **Dependencies**: None
- **Interface**: Authentication/session APIs consumed by admin UI.

### 002-school-operations-service

- **Purpose**: Manage classes, students, programs, dance options, and admin-created registration records.
- **Unit Type**: backend
- **Default Bolt Type**: ddd-construction-bolt
- **Assigned Requirements**: FR-3, FR-4, FR-6, FR-7, FR-8
- **Dependencies**: 001-auth-service for protected access
- **Interface**: REST APIs consumed by admin UI and payment service summaries.

### 003-payment-service

- **Purpose**: Manage payment options and student payment tracking by month or term.
- **Unit Type**: backend
- **Default Bolt Type**: ddd-construction-bolt
- **Assigned Requirements**: FR-5
- **Dependencies**: 001-auth-service, 002-school-operations-service
- **Interface**: REST APIs consumed by admin UI; reads student references.

### 004-admin-ui

- **Purpose**: Provide the protected futuristic admin dashboard and management screens.
- **Unit Type**: frontend
- **Default Bolt Type**: simple-construction-bolt
- **Assigned Requirements**: FR-1, FR-2, FR-3, FR-4, FR-5, FR-6, FR-7, FR-8
- **Dependencies**: 001-auth-service, 002-school-operations-service, 003-payment-service
- **Interface**: Next.js UI consuming backend APIs.

## Requirement-to-Unit Mapping

- **FR-1**: Simple Admin Authentication → `001-auth-service`, `004-admin-ui`
- **FR-2**: Admin Dashboard Overview → `004-admin-ui`
- **FR-3**: Class List Management → `002-school-operations-service`, `004-admin-ui`
- **FR-4**: Student Records → `002-school-operations-service`, `004-admin-ui`
- **FR-5**: Payment Options and Tracking → `003-payment-service`, `004-admin-ui`
- **FR-6**: Program Details Management → `002-school-operations-service`, `004-admin-ui`
- **FR-7**: Dance Options Catalog → `002-school-operations-service`, `004-admin-ui`
- **FR-8**: Registration Baseline → `002-school-operations-service`, `004-admin-ui`

## Dependency Graph

```text
001-auth-service
        │
        ▼
002-school-operations-service ──► 003-payment-service
        │                              │
        └──────────────┬───────────────┘
                       ▼
                 004-admin-ui
```
