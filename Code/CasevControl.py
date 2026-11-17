#!/usr/bin/env python3                                                                                                                                                                                                                                                        
# -*- coding: utf-8 -*-                                                                                                                                                                                                                                                       

subf = '/app/data/'

modelname = "CellConPro.pth"
patchsizemicrons = 15 
qthr = 0.999999
mthr = 0.1
intthr = 0.05


outfilename = "casevcontrol.tiff"


import os, sys, glob, gc, shutil
from PIL import Image
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import scipy.stats as stats
from Model import *


def cohens_d(x, y):
    nx, ny = len(x), len(y)
    dof = nx + ny - 2
    pooled_std = np.sqrt(((nx - 1) * np.var(x, ddof=1) + (ny - 1) * np.var(y, ddof=1)) / dof)
    return (np.mean(x) - np.mean(y)) / pooled_std



input_dir = subf
output_dir = subf + "output"

channelfilename = input_dir + "channelNames.txt"
labelfilename = input_dir + "labels.txt"
Image.MAX_IMAGE_PIXELS = 9000000000000


scorethr = float(sys.argv[1])
patchsize = int(np.round(patchsizemicrons/float(sys.argv[2])))

DNA = sys.argv[3]
C1 = sys.argv[4]
C2 = sys.argv[5]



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

alllabels = []
with open(labelfilename, 'r') as f:
    for line in f:
        val = line.rstrip().split(":")[1]
        alllabels.append(val)

alllabels = list(np.unique(alllabels))
if len(np.unique(alllabels)) != 2:
    print("Please check labels, should be 2")
    sys.exit(1)

label0 = alllabels[0]
label1 = alllabels[1]

labels = {}
with open(labelfilename, 'r') as f:
    for line in f:
        val = line.rstrip().split(":")
        if val[1] == label0:
            labels[val[0]] = 0
        if val[1] == label1:
            labels[val[0]] = 1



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

sampleprob1 = []
sampleprob2 = []
sampleprob3 = []
sampleprob4 = []
all_y = []

for file_path in glob.glob(os.path.join(input_dir, "*.tif")):
    print("File: " + file_path,flush=True)
    patchcounts = np.zeros((1, 5), dtype=np.int64)
    with Image.open(file_path) as im:
        imgarray = np.zeros((len(usechannels),im.size[1],im.size[0]),dtype=np.float32)
        for i, chval in enumerate(usechannels):
            im.seek(chval)
            img1 = np.array(im)  
            valm = np.quantile(img1, qthr)
            if valm == 0:
               valm = 1e-20
            img1 = img1.astype(np.float32)
            img1 /= valm
            np.clip(img1, 0, 1, out=img1)
            imgarray[i, :, :] = img1
            del img1
    allpatches = []
    for i in range(0,imgarray.shape[1],patchsize//2):
        for j in range(0,imgarray.shape[2],patchsize//2):
            if (i > imgarray.shape[1] - patchsize) or (j > imgarray.shape[2] - patchsize):
                continue
            nval = np.mean(np.partition(imgarray[0,i:i+patchsize, j:j+patchsize].ravel(), -int(mthr * patchsize**2))[-int(mthr * patchsize**2):])
            c1val = np.mean(np.partition(imgarray[1,i:i+patchsize, j:j+patchsize].ravel(), -int(mthr * patchsize**2))[-int(mthr * patchsize**2):])
            c2val = np.mean(np.partition(imgarray[2,i:i+patchsize, j:j+patchsize].ravel(), -int(mthr * patchsize**2))[-int(mthr * patchsize**2):])
            patchcounts[0,0] += 1
            if nval >= intthr and c1val >= intthr:
                patchcounts[0,1] += 1
            if nval >= intthr and c2val >= intthr:
                patchcounts[0,2] += 1
            if nval >= intthr and c1val >= intthr and c2val >= intthr:
                patchcounts[0,3] += 1
                patchval = imgarray[:,i:i+patchsize,j:j+patchsize]
                allpatches.append(patchval)
    if len(allpatches) > 0:
        allpatches = np.stack(allpatches, axis=0)
        allpatches = torch.from_numpy(allpatches)
        allscores = computeScore(allpatches,model,device)
        allscores = np.asarray(allscores, dtype=np.float32)
        patchcounts[0,4] = np.count_nonzero(allscores >= scorethr)
            
    sampleprob1.append(patchcounts[0,1]/patchcounts[0,0])
    sampleprob2.append(patchcounts[0,2]/patchcounts[0,0])
    sampleprob3.append(patchcounts[0,3]/patchcounts[0,0])
    sampleprob4.append(patchcounts[0,4]/patchcounts[0,0])
    all_y.append(labels[file_path.split("/")[-1]])
    


plt.rcParams.update({
    "font.size": 16,
    "axes.labelsize": 16,
    "axes.linewidth": 1.3,
    "xtick.labelsize": 14,
    "ytick.labelsize": 14,
    "legend.fontsize": 14,
})

plot_titles = [
    f"{C1} Occurrence",
    f"{C2} Occurrence",
    f"{C1}–{C2} Co-occurrence",
    f"{C1}–{C2} Interaction",
]

label0_color = "#9B2C2C"
label1_color = "#A8DDB5"
box_colors = [label0_color, label1_color]

fig = plt.figure(
    figsize=(8, 12),
    facecolor="white",
)

gs = fig.add_gridspec(
    nrows=3,
    ncols=2,
    height_ratios=[1, 0.12, 1],
    hspace=0.18,
    wspace=0.25,
)


axes = [
    fig.add_subplot(gs[0, 0]),
    fig.add_subplot(gs[0, 1]),
    fig.add_subplot(gs[2, 0]),
    fig.add_subplot(gs[2, 1]),
]

legend_ax = fig.add_subplot(gs[1, :])
legend_ax.set_axis_off()

xd_list = [
    np.asarray(sampleprob1),
    np.asarray(sampleprob2),
    np.asarray(sampleprob3),
    np.asarray(sampleprob4)
]

all_y = np.asarray(all_y).ravel()


for i, xd in enumerate(xd_list):
    ax = axes[i]

    all_x = np.asarray(xd).ravel()
    x0 = all_x[all_y == 0]
    x1 = all_x[all_y == 1]
    
    if i == 0:
        n_label0 = x0.shape[0]
        n_label1 = x1.shape[0]

    pval = stats.ranksums(x0, x1).pvalue
    dval = cohens_d(x1, x0)

    groups = [x0, x1]
    bp = ax.boxplot(
        groups,
        patch_artist=True,
        widths=0.6,
        boxprops={
            "edgecolor": "black",
            "linewidth": 1.3,
        },
        whiskerprops={
            "color": "black",
            "linewidth": 1.3,
        },
        capprops={
            "color": "black",
            "linewidth": 1.3,
        },
        medianprops={
            "color": "black",
            "linewidth": 1.6,
        },
        flierprops={
            "marker": "o",
            "markersize": 4,
            "alpha": 0.65,
        },
    )

    for box, color in zip(bp["boxes"], box_colors):
        box.set_facecolor(color)
        box.set_edgecolor("black")
        box.set_alpha(0.8)

    for flier, color in zip(bp["fliers"], box_colors):
        flier.set_markerfacecolor(color)
        flier.set_markeredgecolor("black")
        flier.set_markeredgewidth(0.6)

    ax.set_xticks([])
    ax.set_ylabel("")

    max_data_value = max(
        np.nanmax(group)
        for group in groups
    )

    padding = max(
        max_data_value * 0.35,
        0.05
    )

    new_ymax = max_data_value + padding
    ax.set_ylim(0, new_ymax)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    ax.text(
        0.03,
        0.96,
        plot_titles[i],
        transform=ax.transAxes,
        ha="left",
        va="top",
        fontsize=14,
        fontweight="bold"
    )
    ax.text(
        0.50,
        0.84,
        f"p={pval:.4f}, d={dval:.2f}",
        transform=ax.transAxes,
        ha="center",
        va="top",
        fontsize=13
    )

fig.supylabel(
    "Probability",
    x=0.02,
    y=0.5
)

legend_elements = [
    Patch(
        facecolor=label0_color,
        edgecolor="black",
	linewidth=1.0,
        alpha=0.8,
        label=f"{alllabels[0]}\nn={n_label0}"
    ),
    Patch(
        facecolor=label1_color,
        edgecolor="black",
	linewidth=1.0,
        alpha=0.8,
        label=f"{alllabels[1]}\nn={n_label1}"
    ),
]

legend = legend_ax.legend(
    handles=legend_elements,
    ncol=2,
    frameon=False,
    loc="center",
    handlelength=1.2,
    columnspacing=1.5,
    handletextpad=0.5
)

for text in legend.get_texts():
    text.set_multialignment("center")



tiff_filename = (Path(output_dir) / outfilename).with_suffix(".tiff")
fig.savefig(tiff_filename,format="tiff",dpi=600,facecolor="white",bbox_inches="tight",pad_inches=0.02)

plt.close(fig)












