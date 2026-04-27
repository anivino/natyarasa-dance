# Data Stack

## Overview

The project uses PostgreSQL for relational persistence and a Python-native database access layer in the FastAPI backend.

## Database

PostgreSQL

PostgreSQL is the primary database for application data. It is a strong default for relational full-stack application data, provides mature indexing and query support, and can support JSON fields where controlled flexibility is useful.

## ORM / Database Client

SQLAlchemy + Alembic

SQLAlchemy is used for database access in the FastAPI/Python backend. Alembic is used for schema migrations so database changes are explicit, reviewable, and repeatable across environments.

## Decision Relationships

The backend owns database access through FastAPI and SQLAlchemy. Next.js should communicate with backend APIs rather than directly coupling frontend code to the database unless a later architectural decision changes that boundary.
