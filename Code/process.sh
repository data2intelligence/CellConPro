#!/bin/bash

if [ ! -L /app/data ]; then
    ln -s /mnt/data /app/data          # Not needed outside Docker
fi

INPUT_DIR="/app/data"
OPENSEADRAGON_DIR="/app/openseadragon"
HTMLPAGETEMPLATE="/app/index_temp.html"


if  [[ "$MODE" == "1" ]]; then
    python3 ImageInfer.py $INPUT_DIR $HTMLPAGETEMPLATE $SCORETHR $RESOLUTION $DNA $C1 $C2 $BFACTOR

    FILE=($INPUT_DIR/output/*_inf.tif)
    BASENAME=$(basename "$FILE" .tif)       
    OUT="$INPUT_DIR/output/${BASENAME}"      
    vips dzsave "$FILE" "$OUT" --layout dz --suffix .jpg[Q=100]
    cp -r $OPENSEADRAGON_DIR $INPUT_DIR/output/

    echo "If running on a cluster, establish an ssh tunnel from your local machine to access the viewer"
    echo "Displaying image on http://localhost:$CPORT"
    python3 -m http.server $CPORT --directory $INPUT_DIR/output
fi

if  [[ "$MODE" == "2" ]]; then
    python3 TopContacts.py $INPUT_DIR $SCORETHR $RESOLUTION $DNA
    echo "Finished run"
fi

if  [[ "$MODE" == "3" ]]; then
    python3 CasevControl.py $INPUT_DIR $SCORETHR $RESOLUTION $DNA $C1 $C2 
    echo "Finished run"
fi
