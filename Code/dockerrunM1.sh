#!/bin/bash

USE_CLUSTER=false

DATA_DIR="$HOME/Desktop/Work/Data"          #Data directory

PORT=8001

scorethr=0.95

resolution=0.754             #ST50-0.754 UPMC-0.377 MmIF-0.274 microns/pixel
DNA=HOECHST1
C1=CD8
C2=CD20

bfactor=2.0                 #brightness enhancement factor for visualization of contact patch


MEMORY="10g"
DETACHED=false


########################

if [[ "$(uname -s)" == "Darwin" && "$(uname -m)" == "arm64" ]]; then
    export PATH="/Applications/Docker.app/Contents/Resources/bin:$PATH"
fi

if [ "$DETACHED" = true ]; then
    DETACH_FLAG="-d"
else
    DETACH_FLAG=""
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

if [[ "$USE_CLUSTER" == "true" ]]; then
    SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
    CLUSTER_IMAGE="cellconpro:gpu"
    CLUSTER_TAR="$SCRIPT_DIR/cellconpro_gpu.tar"

    "$DOCKER_CMD" buildx build \
        --platform linux/amd64 \
        -f "$SCRIPT_DIR/Dockerfile.gpu" \
        -t "$CLUSTER_IMAGE" \
        --load \
        "$SCRIPT_DIR/.." || exit $?

    "$DOCKER_CMD" save \
        -o "$CLUSTER_TAR" \
        "$CLUSTER_IMAGE" || exit $?

    echo "Image saved to: $CLUSTER_TAR."
    exit 0
fi

if command -v nvidia-smi &> /dev/null; then
    echo "NVIDIA GPU detected, using GPU Dockerfile"
    DOCKERFILE="Dockerfile.gpu"
    IMAGE_TAG="cellconpro:gpu"
    IMAGE_TAR="cellconpro_gpu.tar"
    GPU_FLAG="--gpus all"
else
    echo "No NVIDIA GPU detected, using CPU Dockerfile"
    DOCKERFILE="Dockerfile.cpu"
    IMAGE_TAG="cellconpro:cpu"
    IMAGE_TAR="cellconpro_cpu.tar"
    GPU_FLAG=""
fi


echo "Building Docker image '$IMAGE_TAG' from $DOCKERFILE ..."

"$DOCKER_CMD" build \
    -f "$DOCKERFILE" \
    -t "$IMAGE_TAG" \
    .. || exit 1



$DOCKER_CMD run $DETACH_FLAG \
    $GPU_FLAG \
    -v "$DATA_DIR":/mnt/data \
    -p "$PORT":"$PORT" \
    -e MODE=1 \
    -e SCORETHR="$scorethr" \
    -e RESOLUTION="$resolution" \
    -e DNA="$DNA" \
    -e C1="$C1" \
    -e C2="$C2" \
    -e CPORT="$PORT" \
    -e BFACTOR="$bfactor" \
    --memory="$MEMORY" \
    $IMAGE_TAG
