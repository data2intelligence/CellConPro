#!/bin/bash

if [ ! -L /app/data ]; then
    ln -s /mnt/data /app/data
fi


if  [[ "$MODE" == "1" ]]; then
    python ImageInfer.py $SCORETHR $RESOLUTION $DNA $C1 $C2 $BFACTOR

    FILE=(/app/data/output/*_inf.tif)
    FILE="${FILE[0]}"
    BASENAME=$(basename "$FILE" .tif)       
    OUT="/app/data/output/${BASENAME}"      
    vips dzsave "$FILE" "$OUT" --layout dz --suffix .jpg[Q=100]
    cp -r /app/openseadragon /app/data/output/

    echo "Displaying image on localhost:$CPORT"
    echo "First establish ssh tunnel if running on cluster"
    python -m http.server $CPORT --directory /app/data/output
fi

if  [[ "$MODE" == "2" ]]; then
    python TopContacts.py $SCORETHR $RESOLUTION $DNA
    echo "Finished run"
fi

if  [[ "$MODE" == "3" ]]; then
    python CasevControl.py $SCORETHR $RESOLUTION $DNA $C1 $C2 
    echo "Finished run"
fi
