#!/bin/bash

if [ ! -L /app/data ]; then
    ln -s /mnt/data /app/data
fi

mkdir -p /app/data/output

if  [[ "$MODE" == "1" ]]; then
    python ImageInfer.py $SCORETHR $RESOLUTION $DNA $C1 $C2 $BFACTOR

    FILE=(/app/data/output/*_inf.tif)
    FILE="${FILE[0]}"
    BASENAME=$(basename "$FILE" .tif)       
    OUT="/app/data/output/${BASENAME}"      
    vips dzsave "$FILE" "$OUT" --layout dz --suffix .jpg[Q=100]

    echo "Displaying image on localhost:$EPORT"
    python -m http.server 8001
fi

if  [[ "$MODE" == "2" ]]; then
    python TopContacts.py $SCORETHR $RESOLUTION $DNA
fi

if  [[ "$MODE" == "3" ]]; then
    python CasevControl.py $SCORETHR $RESOLUTION $DNA $C1 $C2 
fi
