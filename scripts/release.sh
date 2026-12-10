#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
action=${1:-}
username=${2:-}
tag=${3:-}
if [[ ! "$action" =~ ^(build|push)$ || ! "$username" =~ ^[a-z0-9][a-z0-9_-]+$ || ! "$tag" =~ ^[A-Za-z0-9_][A-Za-z0-9_.-]{0,127}$ ]]; then
    echo "Usage: bash scripts/release.sh build|push DOCKERHUB_USERNAME IMAGE_TAG" >&2
    exit 2
fi
for service in frontend backend; do
    image="$username/taskflow-$service:$tag"
    if [[ "$action" == build ]]; then
        docker build --tag "$image" "./$service"
    else
        docker image inspect "$image" >/dev/null
        docker push "$image"
    fi
done
