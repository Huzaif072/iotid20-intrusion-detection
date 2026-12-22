#!/usr/bin/env sh
# Builds all images with the semantic version tag (IMAGE_TAG, default v1.0.0) and also tags them :latest.
set -eu
cd "$(dirname "$0")/.."
TAG="${IMAGE_TAG:-v1.0.0}"
IMAGE_TAG="$TAG" docker compose build
for svc in ml-service backend-php frontend; do
  docker tag "iotid20/$svc:$TAG" "iotid20/$svc:latest"
done
docker images --filter "reference=iotid20/*" --format "table {{.Repository}}\t{{.Tag}}\t{{.Size}}"
