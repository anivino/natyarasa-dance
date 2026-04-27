# Tech Stack

## Overview

This project is a full-stack web application using TypeScript for the frontend and Python for backend/API logic. Next.js and FastAPI provide a clear split between the React web experience and Python service layer.

## Languages

Python + TypeScript

TypeScript is used for the frontend application, providing type safety across UI code and integration boundaries. Python is used for backend/API logic, making the service layer well suited for data, automation, and AI-oriented workflows.

## Framework

Next.js + FastAPI

Next.js provides the React application framework, routing, and frontend rendering model. FastAPI provides the Python API layer with typed request/response models, async support, and generated API documentation.

## Authentication

TBD / not initially

Authentication is not required for the first pass. If user accounts or protected workflows become necessary, the authentication standard should be revisited before implementation.

## Infrastructure & Deployment

TBD

Deployment is intentionally deferred. The application should avoid infrastructure-specific assumptions until a target hosting model is selected.

## Package Manager

bun

## Decision Relationships

The Python + TypeScript split implies a frontend/backend boundary between Next.js and FastAPI. API contracts should be treated as a shared concern, with request and response schemas kept explicit to reduce drift between the two runtimes.
