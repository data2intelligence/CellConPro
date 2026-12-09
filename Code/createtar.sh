#!/bin/bash


if [[ "$(uname -s)" == "Darwin" && "$(uname -m)" == "arm64" ]]; then
    export PATH="/Applications/Docker.app/Contents/Resources/bin:$PATH"
fi

if [ -n "$DOCKER_PATH" ]; then
    DOCKER_CMD="$DOCKER_PATH"             # Executable location in DOCKER_PATH
else
    if ! command -v docker &> /dev/null; then
        echo "Error: docker not found in PATH. Please install Docker Desktop (macOS/Windows) or Docker Engine (Linux)."
        exit 1
    fi
    DOCKER_CMD=$(command -v docker)
fi

DOCKERFILE="Dockerfile.gpu"
IMAGE_TAG="cellconpro:gpu"
IMAGE_TAR="cellconpro_gpu.tar"

"$DOCKER_CMD" buildx build \
    --platform linux/amd64 \
    -f "$DOCKERFILE" \
    -t "$IMAGE_TAG" \
    --load \
    .. || exit $?

"$DOCKER_CMD" save \
    -o "$IMAGE_TAR" \
    "$IMAGE_TAG" || exit $?

echo "Docker image saved as: $IMAGE_TAR."

"$DOCKER_CMD" image rm "$IMAGE_TAG"
