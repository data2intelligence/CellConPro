#!/usr/bin/env python3                                                                                                                                                                                                                                                        
# -*- coding: utf-8 -*-                                                                                                                                                                                                                                                       


subf = '/app/data/'

modelname = "CellConPro.pth"
patchsizemicrons = 15 
qthr = 0.999999
mthr = 0.1
intthr = 0.05




import os, sys, glob, gc, shutil
from PIL import Image
import cv2 as cv
import json
import tifffile as tiff
from Model import *

input_dir = subf
output_dir = subf + "output"

channelfilename = input_dir + "channelNames.txt"
Image.MAX_IMAGE_PIXELS = 9000000000000
fnt = cv.FONT_HERSHEY_SIMPLEX
max_val = 65535

scorethr = float(sys.argv[1])
patchsize = int(np.round(patchsizemicrons/float(sys.argv[2])))

DNA = sys.argv[3]
C1 = sys.argv[4]
C2 = sys.argv[5]

bfactor = sys.argv[6]


usechannels = [0] * 3
usechannelnames = [""] * 3
count = -1 
with open(channelfilename, 'r') as f:
    for line in f:
        count += 1
        val = line.rstrip().split(" ")[0]
        if val == DNA and usechannelnames[0] != "DNA":
            usechannels[0] = count
            usechannelnames[0] = "DNA"
        if val == C1:
            usechannels[1] = count
            usechannelnames[1] = val
        if val == C2:
            usechannels[2] = count
            usechannelnames[2] = val	


if "" in usechannelnames:
    print("Channels not found. Please check names.")
    sys.exit(1)


if torch.backends.mps.is_available(): 
    device = torch.device("mps") 
elif torch.cuda.is_available(): 
    device = torch.device("cuda") 
else: 
    device = torch.device("cpu")
print(f"Device: {device}")
model = loadmodel(modelname,device)


if os.path.exists(output_dir):
    shutil.rmtree(output_dir)
os.makedirs(output_dir)


file_path = glob.glob(os.path.join(input_dir, "*.tif"))[0]
filename = os.path.basename(file_path)
basename, ext = os.path.splitext(filename)
all_patches = []
all_patches_ij = []
with Image.open(file_path) as im:
    for i, chval in enumerate(usechannels):
        im.seek(chval)
        img1 = np.array(im)  
        if i == 0:
            height, width = img1.shape
            imgarray = np.zeros((3, height, width), dtype=np.float32)
        valm = np.quantile(img1, qthr)
        if valm == 0:
            valm = 1e-20
        img1 = img1.astype(np.float32)
        img1 /= valm
        np.clip(img1, 0, 1, out=img1)
        imgarray[i, :, :] = img1
        del img1
            
for i in range(0,imgarray.shape[1],patchsize//2):
    for j in range(0,imgarray.shape[2],patchsize//2):
        if (i > imgarray.shape[1] - patchsize) or (j > imgarray.shape[2] - patchsize):
            continue
        val0 = np.mean(np.partition(imgarray[0,i:i+patchsize, j:j+patchsize].ravel(), -int(mthr * patchsize**2))[-int(mthr * patchsize**2):], dtype=np.float32)
        val1 = np.mean(np.partition(imgarray[1,i:i+patchsize, j:j+patchsize].ravel(), -int(mthr * patchsize**2))[-int(mthr * patchsize**2):], dtype=np.float32)
        val2 = np.mean(np.partition(imgarray[2,i:i+patchsize, j:j+patchsize].ravel(), -int(mthr * patchsize**2))[-int(mthr * patchsize**2):], dtype=np.float32)
        if val0 < intthr or val1 < intthr or val2 < intthr:
            continue
        patchval = imgarray[:,i:i+patchsize,j:j+patchsize]
        all_patches.append(patchval.astype(np.float32))
        all_patches_ij.append((i,j))
        	

all_patches = np.array(all_patches)
all_patches = torch.from_numpy(all_patches)

allscores = computeScore(all_patches,model,device)
all_patches_ij = [patch for patch, score in zip(all_patches_ij, allscores) if score >= scorethr]

imgarray = np.ascontiguousarray((imgarray[[2,1,0]]*max_val).astype(np.uint16).transpose(1, 2, 0))
    
#for l in range(len(all_patches_ij)):
#    cv.rectangle(imgarray, (all_patches_ij[l][1],all_patches_ij[l][0]), (all_patches_ij[l][1]+patchsize-1,all_patches_ij[l][0]+patchsize-1), (max_val,max_val,max_val), 1)

boxes = []
for l in range(len(all_patches_ij)):
    y = int(all_patches_ij[l][0])
    x = int(all_patches_ij[l][1])

    boxes.append({
        "id": l,
        "x": x,
        "y": y,
        "w": patchsize,
        "h": patchsize
    })

json_path = os.path.join(output_dir, basename + "_boxes.json")
with open(json_path, "w") as f:
    json.dump(boxes, f)
    
    
cv.putText(imgarray, usechannelnames[0], (int(imgarray.shape[1]*0.5),15), fnt, 0.5, (0,0,max_val), 1)
cv.putText(imgarray, usechannelnames[1], (int(imgarray.shape[1]*0.7),15), fnt, 0.5, (0,max_val,0), 1)
cv.putText(imgarray, usechannelnames[2], (int(imgarray.shape[1]*0.9),15), fnt, 0.5, (max_val,0,0), 1)

out_path = os.path.join(output_dir, basename + "_inf.tif")
tiff.imwrite(out_path,imgarray)

with open('/app/index_temp.html', 'r') as file:
    data = file.read()
data = data.replace("$IMG_NAME", basename)
data = data.replace("$BFACTOR", bfactor)
html_path = os.path.join(output_dir, "index.html")
with open(html_path, 'w') as file:
    file.write(data)


        












    
