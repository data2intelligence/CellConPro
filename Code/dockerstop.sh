#!/bin/bash

if [[ "$(uname -s)" == "Darwin" && "$(uname -m)" == "arm64" ]]; then
    export PATH="/Applications/Docker.app/Contents/Resources/bin:$PATH"
fi

if [[ -n "${DOCKER_PATH:-}" ]]; then
    DOCKER_CMD="$DOCKER_PATH"
else
    if ! command -v docker >/dev/null 2>&1; then
        echo "Error: Docker not found."
        exit 1
    fi
    DOCKER_CMD=$(command -v docker)
fi

IMAGE_REPOSITORY="cellconpro"

images=$(
    "$DOCKER_CMD" images \
        --filter "reference=${IMAGE_REPOSITORY}:*" \
        --format '{{.Repository}}:{{.Tag}}'
)

if [[ -z "$images" ]]; then
    echo "No ${IMAGE_REPOSITORY} images found."
    exit 0
fi

for image in $images; do
    containers=$(
        "$DOCKER_CMD" ps -aq \
            --filter "ancestor=$image"
    )

    if [[ -n "$containers" ]]; then
        echo "Removing containers created from $image..."
        "$DOCKER_CMD" rm -f $containers
    fi

    echo "Removing image $image..."
    "$DOCKER_CMD" image rm -f "$image"
done