#!/bin/bash

DATA_DIR="/Users/ghoshroyg2/Desktop/Work/CODEX/Stanford50Markers/CellConProDocker/Data" #Data  directory
MODE=1                       #1: SINGLE IMAGE SINGLE PAIR 2: FIND TOP CONTACTS 3: CASE vs CONTROL


MEMORY="10g"
DETACHED=false

resolution=0.754             #ST50-0.754 UPMC-0.377 MmIF-0.274 microns/pixel


DNA=HOECHST1
scorethr=0.95


## For Mode 1 or 3
C1=CD8
C2=CD20

## For Mode 1
bfactor=2.0                 #brightness enhancement factor for visualization of contact patch
PORT=8001






########################

if [[ "$(uname -s)" == "Darwin" && "$(uname -m)" == "arm64" ]]; then
    export PATH="/Applications/Docker.app/Contents/Resources/bin:$PATH"
fi
###add amd for cluster
if [ "$DETACHED" = true ]; then
    DETACH_FLAG="-d"
else
    DETACH_FLAG=""
fi

if [ -n "$DOCKER_PATH" ]; then
    DOCKER_CMD="$DOCKER_PATH"
else
    if ! command -v docker &> /dev/null; then
        echo "Error: docker not found in PATH. Please install Docker Desktop (macOS/Windows) or Docker Engine (Linux)."
        exit 1
    fi
    DOCKER_CMD=$(command -v docker)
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


if ! $DOCKER_CMD image inspect $IMAGE_TAG > /dev/null 2>&1; then
    if [ -f "$IMAGE_TAR" ]; then
        echo "Loading Docker image from $IMAGE_TAR ..."
        $DOCKER_CMD load -i "$IMAGE_TAR"
    else
        echo "Docker image '$IMAGE_TAG' not found, building from $DOCKERFILE ..."
        $DOCKER_CMD build -f $DOCKERFILE -t $IMAGE_TAG ..
    fi
else
    echo "Docker image '$IMAGE_TAG' already exists. Skipping build."
fi

if  [[ "$MODE" == "1" ]]; then
	$DOCKER_CMD run $DETACH_FLAG \
      	$GPU_FLAG \
      	-v "$DATA_DIR":/mnt/data \
      	-p "$PORT":8001 \
      	-e MODE="$MODE" \
      	-e SCORETHR="$scorethr" \
      	-e RESOLUTION="$resolution" \
      	-e DNA="$DNA" \
      	-e C1="$C1" \
      	-e C2="$C2" \
      	-e EPORT="$PORT" \
      	-e BFACTOR="$bfactor" \
      	--memory="$MEMORY" \
      	$IMAGE_TAG
fi

if  [[ "$MODE" == "2" ]]; then
	$DOCKER_CMD run $DETACH_FLAG \
      	$GPU_FLAG \
      	-v "$DATA_DIR":/mnt/data \
      	-e MODE="$MODE" \
      	-e SCORETHR="$scorethr" \
      	-e RESOLUTION="$resolution" \
      	-e DNA="$DNA" \
      	--memory="$MEMORY" \
      	$IMAGE_TAG
fi

if  [[ "$MODE" == "3" ]]; then
	$DOCKER_CMD run $DETACH_FLAG \
      	$GPU_FLAG \
      	-v "$DATA_DIR":/mnt/data \
      	-e MODE="$MODE" \
      	-e SCORETHR="$scorethr" \
      	-e RESOLUTION="$resolution" \
      	-e DNA="$DNA" \
      	-e C1="$C1" \
      	-e C2="$C2" \
      	--memory="$MEMORY" \
      	$IMAGE_TAG
fi

