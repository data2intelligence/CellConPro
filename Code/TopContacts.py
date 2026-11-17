#!/usr/bin/env python3                                                                                                                                                                                                                                                        
# -*- coding: utf-8 -*-                                                                                                                                                                                                                                                       

subf = '/app/data/'

modelname = "CellConPro.pth"
patchsizemicrons = 15 
qthr = 0.999999
mthr = 0.1
intthr = 0.05
topcount = 5
offsetx = 0
offsety = 80
offsetnums = [-50,-10,30,50]

tablefilename = "topcontacts.txt"
outfilename = "topcontacts.tiff"


import os, sys, glob, gc, shutil
from PIL import Image
from pathlib import Path
import matplotlib.pyplot as plt
from scipy.stats import gaussian_kde
from Model import *

input_dir = subf
output_dir = subf + "output"

channelfilename = input_dir + "channelNames.txt"
corechannelfilename = input_dir + "coreChannels.txt"
Image.MAX_IMAGE_PIXELS = 9000000000000


scorethr = float(sys.argv[1])
patchsize = int(np.round(patchsizemicrons/float(sys.argv[2])))

DNA = sys.argv[3]


def minmax(arr):
    return (arr - np.min(arr)) / (np.max(arr) - np.min(arr) + 1e-20)


corechannels = []
if Path(corechannelfilename).is_file():
    with open(corechannelfilename, 'r') as f:
        for line in f:
            corechannels.append(line.rstrip().split(" ")[0])


usechannels = []
usechannelnames = []
count = -1 
with open(channelfilename, 'r') as f:
    for line in f:
        count += 1
        val = line.rstrip().split(" ")[0]
        if val == DNA and "DNA" not in usechannelnames:
            usechannels.insert(0, count)
            usechannelnames.insert(0, "DNA")
            continue
        if "DNA" in val.upper() or "DAPI" in val.upper() or "HOECHST" in val.upper() or "HOCHST" in val.upper() or "DRAQ" in val.upper() or "EMPTY" in val.upper() or "BLANK" in val.upper():
            continue
        if len(corechannels) == 0:
            usechannels.append(count)
            usechannelnames.append(val)
        elif val in corechannels:
            usechannels.append(count)
            usechannelnames.append(val)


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


allcombs = []
for i in range(len(usechannels)-1):
    for j in range(i+1,len(usechannels)-1):
        allcombs.append(str(i)+"#"+str(j))

pairnum = len(allcombs)
sampleprob1 = [[] for i in range(pairnum)]
sampleprob2 = [[] for i in range(pairnum)]
samplecount = []


for file_path in glob.glob(os.path.join(input_dir, "*.tif")):
    print("File: " + file_path,flush=True)
    patchcounts = np.zeros((1, len(usechannels) + pairnum), dtype=np.int64)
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
    paircount = -1
    for c1 in range(1,len(usechannels)-1):
        for c2 in range(c1+1,len(usechannels)):
            paircount += 1
            print("Channel pair: " + str(paircount),flush=True)
            allpatches = []
            for i in range(0,imgarray.shape[1],patchsize//2):
                for j in range(0,imgarray.shape[2],patchsize//2):
                    if (i > imgarray.shape[1] - patchsize) or (j > imgarray.shape[2] - patchsize):
                        continue
                    nval = np.mean(np.partition(imgarray[0,i:i+patchsize, j:j+patchsize].ravel(), -int(mthr * patchsize**2))[-int(mthr * patchsize**2):])
                    c1val = np.mean(np.partition(imgarray[c1,i:i+patchsize, j:j+patchsize].ravel(), -int(mthr * patchsize**2))[-int(mthr * patchsize**2):])
                    c2val = np.mean(np.partition(imgarray[c2,i:i+patchsize, j:j+patchsize].ravel(), -int(mthr * patchsize**2))[-int(mthr * patchsize**2):])
                    if c1 == 1:
                        if nval >= intthr and c2val >= intthr:
                            patchcounts[0,c2] += 1
                        if c2 == 2:
                            patchcounts[0,0] += 1
                            if nval >= intthr and c1val >= intthr:
                                patchcounts[0,c1] += 1
                    if nval >= intthr and c1val >= intthr and c2val >= intthr:
                        patchval = imgarray[[0,c1,c2],i:i+patchsize,j:j+patchsize]
                        allpatches.append(patchval)
            if len(allpatches) > 0:
                allpatches = np.stack(allpatches, axis=0)
                allpatches = torch.from_numpy(allpatches)
                allscores = computeScore(allpatches,model,device)
                allscores = np.asarray(allscores, dtype=np.float32)
                patchcounts[0,len(usechannels)+paircount] = np.count_nonzero(allscores >= scorethr)
            sampleprob1[paircount].append(patchcounts[0,len(usechannels)+paircount]/patchcounts[0,0])
            sampleprob2[paircount].append(patchcounts[0,c1]*patchcounts[0,c2]/(patchcounts[0,0]*patchcounts[0,0]))
    samplecount.append(patchcounts[0,0])




ally = np.array([np.average(s, weights=samplecount) for s in sampleprob1])
allx = np.array([np.average(s, weights=samplecount) for s in sampleprob2])

y_l = np.percentile(ally,25)
x_u = np.percentile(allx,75)

xy_mask = ( ~((allx >= x_u) & (ally < y_l)) & (allx > 0) & (ally > 0))

x = allx[xy_mask]
y = ally[xy_mask]
combs = [c for c, m in zip(allcombs, xy_mask) if m]

plt.rcParams.update({
    "font.size": 16,
    "axes.labelsize": 16,
    "axes.linewidth": 1.3,
    "xtick.labelsize": 14,
    "ytick.labelsize": 14,
    "legend.fontsize": 14
})

fig, ax = plt.subplots(figsize=(8,8), facecolor="white")

xy = np.vstack([np.log10(x), np.log10(y)])
kde = gaussian_kde(xy)(xy)
idx = kde.argsort()
x, y, kde = x[idx], y[idx], kde[idx]
combs = [combs[i] for i in idx]

sc = ax.scatter(x, y, c=kde, s=7, cmap='viridis')
ax.text(
    0.03, 0.03, f"n = {len(x)}",
    transform=ax.transAxes,
    ha="left", va="bottom"
)
cbar = fig.colorbar(sc, ax=ax, fraction=0.025, pad=0.01, shrink=0.5)
cbar.set_label('Density (KDE)', fontsize=12)
cbar.ax.yaxis.set_label_position('right')
cbar.ax.tick_params(labelsize=10)

ax.set_aspect('equal', adjustable='box')
ax.set_xlabel('Mean Product of Occurrence Probabilities (log scale)')
ax.set_ylabel('Mean Interaction Probability (log scale)')

ax.set_xscale('log')
ax.set_yscale('log')

low = min(np.min(x), np.min(y))
high = max(np.max(x), np.max(y))

ax.set_xlim(low, high)
ax.set_ylim(low, high)

a, b = np.polyfit(np.log10(x), np.log10(y), 1)

xfit = np.linspace(x.min(), x.max(), 200)
yfit = 10**(a * np.log10(xfit) + b)

ax.plot(xfit, yfit, color='red', linewidth=1.3)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)

y_pred = 10**(a * np.log10(x) + b)
vertical_dev = np.log10(y) - np.log10(y_pred)
kde_comp = -np.log10(kde)

S_obs = 0.5*minmax(vertical_dev) + 0.5*minmax(kde_comp)

obs_score = dict(zip(combs, S_obs))

np.random.seed(10)
K = 10000

counts = {c: 0 for c in combs}
denom = {c: 0 for c in combs}

for k in range(K):
    y_perm = np.random.permutation(ally)
    xyp_mask = ( ~((allx >= x_u) & (y_perm < y_l)) & (allx > 0) & (y_perm > 0))
    xp = allx[xyp_mask]
    yp = y_perm[xyp_mask]
    combsp = [c for c, m in zip(allcombs, xyp_mask) if m]
    xy = np.vstack([np.log10(xp), np.log10(yp)])
    kde_p = gaussian_kde(xy)(xy)
    ap, bp = np.polyfit(np.log10(xp), np.log10(yp), 1)
    y_predp = 10**(ap * np.log10(xp) + bp)
    vertical_devp = np.log10(yp) - np.log10(y_predp)
    kde_compp = -np.log10(kde_p)
    S_perm = 0.5*minmax(vertical_devp) + 0.5*minmax(kde_compp)
    perm_score = dict(zip(combsp, S_perm))
    for c in combs:
        if c in perm_score:
            denom[c] += 1
            if perm_score[c] >= obs_score[c]:
                counts[c] += 1

p_values = np.array([
    (1 + counts[c]) / (1 + denom[c])
    for c in combs
])

sorted_results = sorted(
    zip(combs, S_obs, p_values),
    key=lambda x: x[1],
    reverse=True
)


count = 0
tcomb = []
with open(Path(output_dir) / tablefilename, "w") as file:
    for comb, score, pval in sorted_results:
        c1 = int(comb.split("#")[0]) + 1
        c2 = int(comb.split("#")[1]) + 1
        print(
            f"{usechannelnames[c1]}-{usechannelnames[c2]}: "
            f"score={score:.3g}, "
            f"p={pval:.4g} ", file=file)
        count += 1
        if count <= topcount:
            tcomb.append(comb)

plt.tight_layout()


icount = -1
for xi, yi, combi in zip(x, y, combs):
    if combi in tcomb:
        icount += 1
        c1 = int(combi.split("#")[0]) + 1
        c2 = int(combi.split("#")[1]) + 1
        dx = offsetx
        dy = offsety + int(np.random.choice(offsetnums))
        valc1 = usechannelnames[c1]
        valc2 = usechannelnames[c2]
        ax.annotate(f"{valc1}-{valc2}",xy=(xi, yi),xycoords="data",xytext=(dx,dy),textcoords="offset points",ha="center",va="bottom",arrowprops=dict(color='orange', arrowstyle='->', lw=1.5))
        if icount == topcount-1:
            break


tiff_filename = (Path(output_dir) / outfilename).with_suffix(".tiff")
plt.savefig(tiff_filename,format="tiff",dpi=600,facecolor="white",bbox_inches="tight",pad_inches=0.02)
plt.close()

