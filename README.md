# CellConPro: heterotypic cell-cell contact detection from proteomic imaging

CellConPro is a deep learning framework that detects contacts between two cells expressing distinct proteins in multiplexed proteomic images. Users can input multi-channel images accompanied by channel files and the output are the heterotypic contact patches inferred using CellConPro. 

There are 3 modes of running the provided code.

Mode 1: Infer heterotypic contact patches for a pair of proteins in a single image and view the result in a web browser. 

Mode 2: Find top contacts given a list of protein pairs.

Mode 3: Compare case vs control conditions given a pair of proteins.
 

## Dependencies

Docker must be installed and running. All required dependencies are included in the Docker image. If running without Docker, please check Dockerfile and requirements.txt for the list of dependencies. 

## Tutorial:

### Running locally

#### Mode 1

- **Prepare the model and data:** 
  After downloading this CellConPro folder, please download the trained model and sample data (if required) from this <a href="https://doi.org/10.5281/zenodo.23956805" target="_blank">Link</a>. Put the downloaded model CellConPro.pth inside the Code folder of CellConPro. Select the files e.g. inside downloaded ST50 sample data folder - one multi-channel tif file and one channelNames.txt file which contains the names of the channels in order, and put them in a local machine data directory, e.g. "$HOME/Desktop/Work/Data".

- **Set the variables:**
  In the file /path/to/CellConPro/Code/dockerrunM1.sh, please set these variables:
  
  - DATA_DIR to the local machine data directory to be mounted into the container
  - PORT for the local web viewer
  - scorethr for the CellConPro patch score threshold
  - resolution for pixel resolution of input image
  - DNA, C1 and C2 for cell nucleus staining and 2 channel names, matching with the word before first blank space in channelNames.txt name
  - bfactor for brightness enhancement in individual contact patch visualization in local web viewer
  - MEMORY for container memory limit
  - DETACHED for running container in background

- **Run the application:**
  First, open a terminal on the machine and navigate to the Code directory:

  ```bash
  cd /path/to/CellConPro/Code
  ``` 
  
  To run the application by creating a Docker image and starting a container: 

  ```bash
  bash dockerrunM1.sh
  ``` 

  The output image with the inferred heterotypic contact patches can be viewed in a web browser at `http://localhost:8001`, where 8001 is the value of the variable PORT. The corresponding output files are saved in an output folder in the local machine data directory DATA_DIR.

- **Stop the application:**
  When running with default DETACHED=false, press Ctrl+C in the terminal to stop the application and return to the command prompt.
  To delete the CellConPro Docker containers and their associated image 

  ```bash
  bash dockerstop.sh
  ``` 

#### Mode 2

The local machine directory should have one or more multi-channel tif files and a file channelNames.txt which contains the names of the channels in order. The user can run this mode only on a selected set of channels provided in the file coreChannels.txt, whose names should be present in original channelNames.txt (matching with the first word before blank space). A blank or absent coreChannels.txt will run this mode for all possible protein pairs. You can use example files from the folder App1 inside downloaded sample data. Please set the resolution variable in dockerrun.sh accordingly. The variable DNA should point to the cell nucleus staining channel, present in channelNames.txt (matching with first word before blank space). The output files are saved in an output folder in the local machine directory. The first file is topcontacts.txt where heterotypic cell-cell contacts defined by protein pairs are listed in the order of their normalized outlier scores, computed combining the vertical deviation from the fitted trend and the local point sparsity. A permutation p value is also provided for each protein pair. The second file is topcontacts.tiff which shows the top 5 outliers in the log-log plot of mean CellConPro-predicted interaction probability versus mean product of individual protein marker occurrence probabilities.

#### Mode 3

The local machine directory should have two or more multi-channel tif files, a file channelNames.txt which contains the names of the channels in order and another file labels.txt containing the binary labels of every sample in each row in the format SAMPLE:LABEL. You can use example files from the folder App2 inside downloaded sample data. Please set the resolution variable in dockerrun.sh accordingly. The other variables DNA, C1 and C2 should point to the cell nucleus staining and 2 channel names, present in channelNames.txt (matching with the first word before blank space). The output file casevcontrol.tiff is saved in an output folder in the local machine directory. It shows boxplots comparing the two groups of samples in terms of individual protein marker occurrence probabilities, protein co-occurrence probability, and CellConPro predicted interaction probability, along with the Wilcoxon rank-sum test p-value and Cohen's d effect size for each comparison.  

### Running on a GPU cluster

If you want to run CellConPro in a Docker container on a cluster having a GPU, set USE_CLUSTER=true inside dockerrun.sh and the script will produce an exported archive of the DOCKER image in a .tar file. CellConPro can then be run using the .tar file on the cluster with Docker or Apptainer (commonly preferred on shared HPC clusters). 


<br>
Check process.sh to get the terminal commands for running CellConPro in either of the 3 modes without Docker.  

## Contact

For questions, bug reports, or feature requests, please submit an
[issue](https://github.com/data2intelligence/CellConPro/issues). To keep the
issue tracker focused and constructive, advertising or promotional
content is not permitted.