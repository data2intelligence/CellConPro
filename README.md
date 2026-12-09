# CellConPro: heterotypic cell-cell contact detection from proteomic imaging

CellConPro is a deep learning framework that detects contacts between two cells expressing distinct proteins in multiplexed proteomic images. Users can input multi-channel images accompanied by channel files and the output are the heterotypic contact patches inferred using CellConPro. 

There are 3 modes of running the provided code.

Mode 1: Infer heterotypic contact patches for a pair of proteins in a single image and view the result in a web browser. 

Mode 2: Find top contacts given a list of protein pairs.

Mode 3: Compare case vs control conditions given a pair of proteins.
 

## Dependencies

Docker must be installed and running. All required dependencies are included in the Docker image. 

<br>
If running without Docker, please check Dockerfile and requirements.txt for the list of dependencies. 

## Tutorial:

### Running locally

#### Mode 1

- **Prepare the model and data:** 
  After downloading this CellConPro folder, please download the trained model and sample data (if required) from this <a href="https://zenodo.org/records/23956805?preview=1&token=eyJhbGciOiJIUzUxMiJ9.eyJpZCI6IjY5NTRlNDlkLTY2MzMtNDM4OC05MWQzLTZiNmY2MmFkYzgwYiIsImRhdGEiOnt9LCJyYW5kb20iOiIwMmFjYzg0YWI1YWVlNmZmMGNjZWFjM2Q5ZDY0NDQ2NiJ9.sQZmLPIqa7xIv_ACecd0dO-qIRO1_UapYpna2_BmJQ1G68-db_9balaV_iX_zY7enPi2a_b1bjXG6Y_nmkTTFw" target="_blank">Link</a>. Put the downloaded model CellConPro.pth inside the Code folder of CellConPro. Select the files e.g. inside downloaded ST50 sample data folder - one multi-channel tif file and one channelNames.txt file which contains the names of the channels in order, and put them in a local machine data directory, e.g. "$HOME/Desktop/Work/Data".

- **Set the variables:**
  Please skip this step to run in default settings, otherwise change these variables accordingly in the file /path/to/CellConPro/Code/dockerrunM1.sh:
  
  - DATA_DIR to the local machine data directory to be mounted into the Docker container
  - PORT for the local web viewer
  - scorethr for the CellConPro patch score threshold
  - resolution for pixel resolution of input tif image
  - DNA, C1 and C2 for one cell nucleus staining and 2 protein marker channels, matching with the word before first blank space in channelNames.txt name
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

- **Prepare the model and data:** 
  After downloading this CellConPro folder, please download the trained model and sample data (if required) from this <a href="https://zenodo.org/records/23956805?preview=1&token=eyJhbGciOiJIUzUxMiJ9.eyJpZCI6IjY5NTRlNDlkLTY2MzMtNDM4OC05MWQzLTZiNmY2MmFkYzgwYiIsImRhdGEiOnt9LCJyYW5kb20iOiIwMmFjYzg0YWI1YWVlNmZmMGNjZWFjM2Q5ZDY0NDQ2NiJ9.sQZmLPIqa7xIv_ACecd0dO-qIRO1_UapYpna2_BmJQ1G68-db_9balaV_iX_zY7enPi2a_b1bjXG6Y_nmkTTFw" target="_blank">Link</a>. Put the downloaded model CellConPro.pth inside the Code folder of CellConPro. Select the files e.g. inside downloaded App1 sample data folder - one or more multi-channel tif files, a file channelNames.txt which contains the names of the channels in order, and a file coreChannels.txt which contains a selected set of protein marker channels (matching with the word before first blank space in channelNames.txt name), and put them in a local machine data directory, e.g. "$HOME/Desktop/Work/Data". A blank or absent coreChannels.txt will run this mode for all possible protein marker pairs.

- **Set the variables:**
  Please skip this step to run in default settings, otherwise change these variables accordingly in the file /path/to/CellConPro/Code/dockerrunM2.sh:
  
  - DATA_DIR to the local machine data directory to be mounted into the Docker container
  - scorethr for the CellConPro patch score threshold
  - resolution for pixel resolution of input tif images
  - DNA for cell nucleus staining channel, matching with the word before first blank space in channelNames.txt name
  - MEMORY for container memory limit
  - DETACHED for running container in background

- **Run the application:**
  First, open a terminal on the machine and navigate to the Code directory:

  ```bash
  cd /path/to/CellConPro/Code
  ``` 
  
  To run the application by creating a Docker image and starting a container: 

  ```bash
  bash dockerrunM2.sh
  ``` 

  The output files are saved in an output folder in the local machine data directory DATA_DIR. The first file is topcontacts.txt where heterotypic cell-cell contacts defined by protein pairs are listed in the order of their normalized outlier scores, computed combining the vertical deviation from the fitted trend and the local point sparsity. A permutation p value is also provided for each protein pair. The second file is topcontacts.tiff which shows the top 5 outliers in the log-log plot of mean CellConPro-predicted interaction probability versus mean product of individual protein marker occurrence probabilities.

- **Stop the application:**
  To delete the CellConPro Docker containers and their associated image 

  ```bash
  bash dockerstop.sh
  ``` 

#### Mode 3

- **Prepare the model and data:** 
  After downloading this CellConPro folder, please download the trained model and sample data (if required) from this <a href="https://zenodo.org/records/23956805?preview=1&token=eyJhbGciOiJIUzUxMiJ9.eyJpZCI6IjY5NTRlNDlkLTY2MzMtNDM4OC05MWQzLTZiNmY2MmFkYzgwYiIsImRhdGEiOnt9LCJyYW5kb20iOiIwMmFjYzg0YWI1YWVlNmZmMGNjZWFjM2Q5ZDY0NDQ2NiJ9.sQZmLPIqa7xIv_ACecd0dO-qIRO1_UapYpna2_BmJQ1G68-db_9balaV_iX_zY7enPi2a_b1bjXG6Y_nmkTTFw" target="_blank">Link</a>. Put the downloaded model CellConPro.pth inside the Code folder of CellConPro. Select the files e.g. inside downloaded App2 sample data folder - two or more multi-channel tif files, a file channelNames.txt which contains the names of the channels in order, and a file labels.txt containing the binary labels of every sample in each row in the format SAMPLE:LABEL, and put them in a local machine data directory, e.g. "$HOME/Desktop/Work/Data". 

- **Set the variables:**
  Please skip this step to run in default settings, otherwise change these variables accordingly in the file /path/to/CellConPro/Code/dockerrunM3.sh:
  
  - DATA_DIR to the local machine data directory to be mounted into the Docker container
  - scorethr for the CellConPro patch score threshold
  - resolution for pixel resolution of input tif images
  - DNA, C1 and C2 for one cell nucleus staining and 2 protein marker channels, matching with the word before first blank space in channelNames.txt name
  - MEMORY for container memory limit
  - DETACHED for running container in background

- **Run the application:**
  First, open a terminal on the machine and navigate to the Code directory:

  ```bash
  cd /path/to/CellConPro/Code
  ``` 
  
  To run the application by creating a Docker image and starting a container: 

  ```bash
  bash dockerrunM3.sh
  ``` 

  The output file is saved in an output folder in the local machine data directory DATA_DIR. The file casevcontrol.tiff shows boxplots comparing the two groups of samples in terms of individual protein marker occurrence probabilities, protein co-occurrence probability, and CellConPro-predicted interaction probability, along with the two-sided Wilcoxon rank-sum test p-value and Cohen's d effect size for each comparison.  

- **Stop the application:**
  To delete the CellConPro Docker containers and their associated image 

  ```bash
  bash dockerstop.sh
  ``` 

### Running on a GPU cluster

After downloading this CellConPro folder on a local machine, please download the trained model from this <a href="https://zenodo.org/records/23956805?preview=1&token=eyJhbGciOiJIUzUxMiJ9.eyJpZCI6IjY5NTRlNDlkLTY2MzMtNDM4OC05MWQzLTZiNmY2MmFkYzgwYiIsImRhdGEiOnt9LCJyYW5kb20iOiIwMmFjYzg0YWI1YWVlNmZmMGNjZWFjM2Q5ZDY0NDQ2NiJ9.sQZmLPIqa7xIv_ACecd0dO-qIRO1_UapYpna2_BmJQ1G68-db_9balaV_iX_zY7enPi2a_b1bjXG6Y_nmkTTFw" target="_blank">Link</a> and put CellConPro.pth inside the Code folder of CellConPro. Then, open a terminal on the local machine and navigate to the Code directory:

  ```bash
  cd /path/to/CellConPro/Code
  ``` 
  
  To create a Docker image and export it as a .tar archive: 

  ```bash
  bash createtar.sh
  ``` 

  Next, transfer the cellconpro_gpu.tar file created in /path/to/CellConPro/Code to the GPU cluster. If Docker is supported, load the image with docker load and run the application using docker run. If Apptainer is supported (commonly preferred on shared HPC clusters), convert the .tar archive to an Apptainer .sif image and run the application using apptainer run. Follow the cluster’s resource allocation and job submission requirements. 

<br>
If running without Docker, please check /path/to/CellConPro/Code/process.sh to get the terminal commands for running CellConPro in either of the 3 modes.  

## Contact

For questions, bug reports, or feature requests, please submit an
[issue](https://github.com/data2intelligence/CellConPro/issues). To keep the
issue tracker focused and constructive, advertising or promotional
content is not permitted.