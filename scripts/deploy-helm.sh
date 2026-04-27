#!/usr/bin/env sh
set -eu

RELEASE_NAME="${RELEASE_NAME:-natyarasa}"
NAMESPACE="${NAMESPACE:-natyarasa}"
CHART_PATH="${CHART_PATH:-helm/natyarasa}"
VALUES_FILE="${VALUES_FILE:-helm/natyarasa/values-managed.yaml}"
BACKEND_IMAGE_REPOSITORY="${BACKEND_IMAGE_REPOSITORY:-ghcr.io/your-org/natyarasa-backend}"
FRONTEND_IMAGE_REPOSITORY="${FRONTEND_IMAGE_REPOSITORY:-ghcr.io/your-org/natyarasa-frontend}"
IMAGE_TAG="${IMAGE_TAG:-latest}"

helm upgrade --install "$RELEASE_NAME" "$CHART_PATH" \
  --namespace "$NAMESPACE" \
  --create-namespace \
  --values "$VALUES_FILE" \
  --set backend.image.repository="$BACKEND_IMAGE_REPOSITORY" \
  --set backend.image.tag="$IMAGE_TAG" \
  --set frontend.image.repository="$FRONTEND_IMAGE_REPOSITORY" \
  --set frontend.image.tag="$IMAGE_TAG" \
  "$@"
