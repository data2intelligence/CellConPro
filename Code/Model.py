#!/usr/bin/env python3                                                                                                                                                                                                                                                        
# -*- coding: utf-8 -*-                                                                                                                                                                                                                                                       
"""                                                                                                                                                                                                                                                                           
Created on Fri Feb 24 12:32:33 2023                                                                                                                                                                                                                                           
                                                                                                                                                                                                                                                                              
@author: ghoshroyg2                                                                                                                                                                                                                                                           
"""

import numpy as np
import torch
from torch.utils.data import TensorDataset, Dataset, DataLoader
from torchvision import models
import torch.nn as nn
import torch.nn.functional as F



class CellConPro(nn.Module):
    def __init__(self,fc1size=128, fc2size=64, fc1p=0.25, fc2p=0.25):
        super(CellConPro, self).__init__()
        vit = models.vit_b_16(weights=models.ViT_B_16_Weights.IMAGENET1K_V1)
        vit.heads = nn.Identity()
        self.encoder = vit
        dummy_input = torch.randn(1, 3, 224, 224)
        with torch.no_grad():
            dummy_output = self.encoder(dummy_input)
        self.fc1_inputsize = dummy_output.shape[1]
        self.fc1 = nn.Linear(self.fc1_inputsize, fc1size)
        self.fc2 = nn.Linear(fc1size, fc2size)
        self.fc1dropout = nn.Dropout(p=fc1p)
        self.fc2dropout = nn.Dropout(p=fc2p)
        self.fc3 = nn.Linear(fc2size, 1)

    def forward(self, x):
        x = self.encoder(x)
        x = F.relu((self.fc1(x)))
        x = self.fc1dropout(x)
        x = F.relu((self.fc2(x)))
        x = self.fc2dropout(x)
        x = self.fc3(x)
        return x



def loadmodel(modelname,device):
    checkpoint = torch.load(modelname)
    variables = checkpoint["variables"]
    model_state_dict = checkpoint["state_dict"]
    model = CellConPro(fc1size=variables['fc1size'],fc2size=variables['fc2size'],fc1p=variables['fc1p'],fc2p=variables['fc2p'])
    model.load_state_dict(model_state_dict)
    model.to(device)
    model.eval()
    return model



def computeScore(alldata,model,device):
    mean = torch.tensor([0.5, 0.5, 0.5], device=device).view(1,3,1,1)
    std = torch.tensor([0.5, 0.5, 0.5], device=device).view(1,3,1,1)
    pin_memory = device.type == "cuda"
    dl = DataLoader(dataset=TensorDataset(alldata), batch_size=128, shuffle=False, pin_memory=pin_memory)
    allscores = []
    with torch.inference_mode():
        for (batchdata,) in dl:
            batchdata = batchdata.to(device=device, non_blocking=True)
            batchdata = F.interpolate(batchdata, size=(224, 224), mode='bilinear')
            batchdata = (batchdata - mean) / std
            outdata = torch.sigmoid(model(batchdata))
            allscores.extend(outdata.squeeze(-1).cpu().numpy().tolist())
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    return allscores




