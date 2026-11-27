#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu Sep 21 11:37:08 2023

@author: oramos
"""

from leastsquares import leastsquares
from logbins import logbins, logbins2
from twopoints import twopoints 

import numpy as np
import pandas as pd
import math
import matplotlib.pyplot as plt
from matplotlib import gridspec
import matplotlib.cm as cm
import matplotlib.colors as mcolors
import gzip
import re
import os
from scipy.optimize import curve_fit
import scienceplots
plt.style.use('science')
   
def coorno(n, L1):
    x1=n%L1
    x2=n//L1
    return (x1, x2)

def extract_nb(string):
    match = re.search(r'\d+', string)
    return int(match.group()) if match else 0 

def extract_nb2(string):
    match = re.findall(r'\d+', string)
    return int(match[1]) if match else 0

def expfct(x, a, b):
    return a * np.exp(-b * x)
    
def moving_avg(signal, window_size):

    filtered_signal = np.zeros(len(signal))
    
    for i in range(len(signal)):
        start_index = max(0, i - window_size // 2)
        end_index = min(len(signal), i + window_size // 2 + 1)
        filtered_signal[i] = np.mean(signal[start_index:end_index])
    
    return filtered_signal

def read_gz_with_pandas(filepath):
    df = pd.read_csv(filepath, compression='gzip', delim_whitespace=True, header=None)
    return df.to_numpy()

def mainfct(histo, lengthTab, nbins, nmin = 1, nmax = 10):
    
    ext1 = lengthTab-1
    d1 = histo[:]
    d1 = d1 / np.sum(d1) 
        
    ndist = np.zeros((nbins, 2))
    ndistloglog = np.zeros((nbins,2))
    nstat = np.zeros((4))
    ndatafit = np.zeros((2,2))

    ndist = logbins(d1, nbins, ext1)   # logbins of P(s)    
    ndistbis = ndist[~np.isnan(ndist[:, 1])] #Delete bins with nan
    
    rratio = int(nbins/len(ndistbis)) if (int(nbins/len(ndistbis))!=0) else 1 #rescale ratio
    
    for x in range(len(ndistbis)):
        for y in range(2):
            if ndistbis[x,y] == 0:
                ndistloglog[x,y] = ndistloglog[x-1,y]
            else:
                ndistloglog[x,y] = math.log(ndistbis[x,y],10)
        
    nstat = leastsquares(ndistloglog, int(nmin/rratio), int(nmax/rratio))                #best linear fit
    ndatafit = twopoints(ndistloglog, int(nmin/rratio) , int(nmax/rratio), nstat)   #fit line
    
    return ndatafit, ndistloglog, nstat

def mainfct2(histo, lengthTab, nbins, nmin = 1, nmax = 10):
    
    ext1 = lengthTab-1
    d1 = histo[:]
    d1 = d1 / np.sum(d1) 
        
    ndist = np.zeros((nbins, 2))
    ndistloglog = np.zeros((nbins,2))
    nstat = np.zeros((4))
    ndatafit = np.zeros((2,2))

    log_bins, ndist = logbins2(d1, nbins, ext1)   # logbins of P(s)   
    
    filt_ndist = ndist[ndist[:, 1] != 0]
    rratio = int(nbins/len(filt_ndist)) if (int(nbins/len(filt_ndist))!=0) else 1 #Rescale ratio to find the new minimum and maximum bin
    
    for x in range(len(filt_ndist)):
        for y in range(2):
            ndistloglog[x,y] = math.log(filt_ndist[x,y],10)
        
    nstat = leastsquares(ndistloglog, int(nmin/rratio), int(nmax/rratio))                #best linear fit
    ndatafit = twopoints(ndistloglog, int(nmin/rratio) , int(nmax/rratio), nstat)   #fit line
    
    return ndatafit, ndist, nstat, log_bins
    
    
    
    
    
def PDF(avatab, rapportfolderpath, L1, L2, nbins, nsimu):
    body = ''
    lenghtTab = L1 * L2
    nbava = len(avatab)
    Smax = int(max(avatab[:, 4]))
        
    histo, bins = np.histogram(avatab[:, 1], bins = np.arange(lenghtTab+2))
        
    ndatafit, ndistloglog, nstat = mainfct(histo, lenghtTab, nbins)
    ndist = 10**ndistloglog
    ndatafit = 10 ** ndatafit
    
    histo1 , bins1= np.histogram(avatab[:,4], bins = np.arange(Smax))
    ndatafit1, ndistloglog1, nstat1 = mainfct(histo1, Smax , nbins)
    ndist1 = 10**ndistloglog1
    
    
    n = 0
    c = 0
    for i in range(len(histo)):
        try:
            n += histo[i]
        except ValueError:
            n += 0
        if (n * 100 / nbava) > 90 and c == 0:
            body += f"\\noindent 90\% of the avalanches are smaller or equal to size = {i}\\\ \n"
            c += 1
        if (n * 100 / nbava > 95) and c == 1:
            body += f"95\% of the avalanches are smaller or equal to size = {i}\\\ \n"
            c += 1
        if (n * 100 / nbava > 99) and c == 2:
            body += f"99\% of the avalanches are smaller or equal to size = {i}\\\ \n"
            c += 1
        if (n * 100 / nbava > 99.9) and c == 3:
            body += f"99.9\% of the avalanches are smaller or equal to size = {i}\\\ \n\n"
            c += 1
            break
    
    NCURVES = 2 
    cmap = plt.cm.get_cmap('YlOrBr')
    colors = [cmap(1 - i / (NCURVES + 2)) for i in range(NCURVES + 2)]
    
    plt.figure(figsize=(30,30))
    plt.plot(ndist[:,0],ndist[:,1], color = colors[0] , marker = 'o', linestyle = '-',linewidth=6,markersize=6,mec="k", mfc="none", label = 'PDF')
    plt.plot(ndist1[:,0],ndist1[:,1], color = colors[1], marker = 'o', linestyle = '-',linewidth=6,markersize=6,mec="k", mfc="none", label = 'Topplings')
    plt.plot(ndatafit[:,0],ndatafit[:,1],'r--',linewidth = 6, label = f'b = {-nstat[0]:.2f}')
     
    plt.axis([9*10**-1, L1 * L2 *100, 10**-10, 1])
    plt.xscale("log")
    plt.yscale("log")
    plt.xlabel('s(Number of sites) ', fontsize = 70)
    plt.ylabel('$P(s)$', fontsize = 70, rotation  = 0, labelpad=20)
    plt.tick_params(labelsize = 70, axis = 'both', which ='both', width = 5, length = 20) 
    plt.subplots_adjust(left=0.15)
    plt.legend(fontsize = 70)
    plt.savefig(f"{rapportfolderpath}/distrib/distrib{nsimu}.pdf", format = "pdf") 
    plt.close() 
    
    return body
   
def shapeava(folderpath, rapportfolderpath,L1, L2, nu, nshape, nsimu): #x2 represent the columns and x1 the lines of the system 
    
    size1 = 30
    size2 = int(size1 * L1/L2)
    plt.figure(figsize=(size1,size2)) 

    if nu == 0.0 :
        colors = iter(cm.rainbow(np.linspace(0, 1, 10 + 1)))
    else: 
        colors = iter(cm.rainbow(np.linspace(0, 1, nshape+1)))
        
    with open(f"{folderpath}/shape_outputB.txt", "r") as f:
        for i, line in enumerate(f):
            if nu == 0.0 and i < nshape - 10: continue
            
            x1f, x2f = 0, 0
            mdist = -1
            
            x1, x2 = [], []
            col = line.strip().split()
            x1i, x2i = coorno(int(col[-1]), L1) 
            
            for pos in col:
                x1_value, x2_value = coorno(int(pos), L1)
                x1.append(L1 - x1_value)
                x2.append(x2_value)
                
                d1 = x1_value - x1i
                d2 = x2_value - x2i
                dist = math.sqrt(d1 * d1 + d2 * d2)
                if dist >= mdist and dist < L2/2:
                    mdist = dist
                    x1f = L1 - x1_value
                    x2f = x2_value  
                    
            dx1 = x1f - (L1 - x1i)
            dx2 = x2f - x2i
                
            plt.scatter(x2, x1, s = 10, color = next(colors), alpha = 0.5) #x2 = x, x1 = y 
            plt.arrow(x2i, L1 - x1i, dx2, dx1, length_includes_head=True,
                    head_width = 1, head_length = 1)
            plt.axis([0, L2, 0, L1])
    
    plt.xticks([])
    plt.yticks([])
    plt.savefig(f"{rapportfolderpath}/shape/shape{nsimu}.pdf", format = "pdf")  
    plt.close()
    
def posava(folderpath, rapportfolderpath, L1, L2, nshape, nsimu): #x2 represent the columns and x1 the lines of the system 
    size1 = 30
    size2 = int(size1 * L1/L2)
    plt.figure(figsize=(size1,size2)) 
    
    colors = iter(cm.rainbow(np.linspace(0, 1, nshape+1)))
    with open(f"{folderpath}/shape_outputB.txt", "r") as f:
        for line in f:
            col = line.strip().split()
            x1_value, x2_value = coorno(int(col[-1]), L1)
            plt.scatter(x2_value,int(L1 - x1_value), s = 50, color = next(colors), alpha = 0.5) #x2 = x, x1 = y 
    plt.axis([0, L2, 0, L1])
    plt.tick_params(labelsize=50) 
    plt.xticks([])
    plt.yticks([])
    plt.savefig(f"{rapportfolderpath}/position/position{nsimu}.pdf", format = "pdf")  
    plt.close()
            
def snapshots(folderpath, rapportfolderpath, L1, L2, nsimu):
    elements = os.listdir(folderpath)
    files = []
    pattern2 = re.compile(f"^{re.escape(folderpath)}/nav\d+_outputB.txt$")
    pattern2 = re.compile(pattern2)
    
    for element in elements:
        completpath = os.path.join(folderpath, element)
        if os.path.isfile(completpath) and pattern2.match(completpath):
            files.append(element)
    
    files = sorted(files, key = extract_nb)
    
    dimplot2 = len(files) if len(files) < 5 else  3
    dimplot1 = len(files) // dimplot2 + 1
    
    size1 = 20
    size2 = int(size1*0.75 * L1/L2)
    
    plt.figure(figsize=(size1,size2 * dimplot1), dpi = 1200) 
    plt.subplots_adjust(wspace=0.05, hspace=0.05)
    
    k = 1
    l = 1
    for file in files:
        snapshot = np.zeros(L1*L2)   
        match = re.search(r'\d+', file)

        
        j = 0
        with open(f"{folderpath}/{file}") as f: 
            for line in f :
                if not line.startswith('#'):
                    col = line.strip().split("  ")
                    snapshot[j] = col[0]
                    j += 1
            
        sys = np.zeros((L1,L2))
        for n in range(L1*L2):
            x1, x2 = coorno(n, L1)
            sys[x1][x2] = snapshot[n]
            
        plt.subplot(dimplot1, dimplot2, k) 
        plt.imshow(sys, cmap = "binary")
        plt.xticks([])
        plt.yticks([])
        plt.gca().set_aspect('equal', adjustable = 'box')
        k+=1
    
    plt.savefig(f"{rapportfolderpath}/figsnap/figsnap{nsimu}.pdf", format = "pdf")
    plt.close()
    
    snapandside(rapportfolderpath, folderpath, files[-1], L1, L2, nsimu)
   
def snapandside(rapportfolderpath, folderpath, file, L1, L2, nsimu):

    snapshot = np.zeros(L1*L2)   
    match = re.search(r'\d+', file)
    nava = int(match.group())
    
    j = 0
    with open(f"{folderpath}/{file}") as f: 
        for line in f :
            if not line.startswith('#'):
                col = line.strip().split("  ")
                snapshot[j] = col[0]
                j += 1
    
    sys = np.zeros((L1,L2))
    for n in range (L1*L2):
        x1, x2 = coorno(n, L1)
        sys[x1][x2] = snapshot[n]

    plt.figure(figsize = (20,6), dpi = 1200) 
    plt.subplots_adjust(wspace=0.05, hspace=0.05)
    plt.subplot(2, 1, 1) 
    plt.imshow(sys, cmap = "binary")
    plt.xticks([])
    plt.yticks([])
    plt.subplot(2,1,2)
    plt.plot(sys[L1-1][:])
    plt.xlim(0,L2)
    plt.ylim(0,1)
    plt.tick_params(labelsize = 20, axis = 'both', which ='both', width = 2, length = 10) 
    plt.savefig(f'{rapportfolderpath}/snapandside/snapandside{nsimu}.pdf', format = 'pdf')
    plt.close()
    
def correlation(folderpath, rapportfolderpath, tcorrel, L1, L2, nbava, nl, iniava, deltaava, nsimu, corrlen):#Need to be fixed if we have more than 1 line for corr
    L22 = int(L2/2)
    tcorrelp = tcorrel.copy()
    clen = -1
    try:
        clen = corrlen[-1,0]
    except IndexError as e:
        print('No clen found')
        pass
    if tcorrelp[0] == -1: tcorrelp[0] = nbava
    if clen <= 15: clen = 15
        
    y = [int(L1 * (i + 1) / nl) for i in range(nl)]
            
    corrdata = np.zeros((L22, nl))
    x = np.arange(L22)

    plt.figure(figsize=(30,30)) 
    spec = gridspec.GridSpec(ncols=nl, nrows=1, width_ratios=[1]*nl)
    
    j = 0
    time = iniava
    with open(f"{folderpath}/tf_outputB.txt", "r") as f:
        for line in f :
            if not line.startswith('#') and not len(line.strip()) == 0:
                if time in tcorrelp:
                    col = line.strip().split(" ")
                    for l in range(nl):
                        corrdata[j][l] = float(col[l])
                        
                j += 1 
                
                if j == L22:  
                    if time in tcorrelp:
                        plt.subplots_adjust(wspace=0.15, hspace=0.1)
                        for k in range(nl):
                            if corrdata[2,k] >= 0.1:
                                popt, pcov = curve_fit(expfct, x[2:int(clen)], corrdata[2:int(clen), k])
                                a, b = popt
                                y_fit = expfct(x[2:int(clen)], a, b)
                            
                            fig, ax1 = plt.subplots(figsize=(30,30))
                            ax1.plot(x[:], corrdata[:, k], label=f"{time:.1e} avalanches")
                            if corrdata[2,k] >= 0.1: ax1.plot(x[2:int(clen)], y_fit, color = 'red', label = f'exp fit: '+ r'$\epsilon$' + f' = {1/b:.2f}')
                            ax1.set_title(f"x = {y[k]}", fontsize = 70)
                            ax1.set_xlabel("y", fontsize = 70) 
                            ax1.set_ylabel("$C_{x}(y)$", fontsize = 70, rotation = 0, labelpad=20)
                            ax1.tick_params(labelsize = 70, axis = 'both', which ='both', width = 5, length = 20) 
                            ax1.set_xlim(0, int(L2/2))
                            ax1.legend(fontsize=60)
                            
                            left, bottom, width, height = [.44, 0.345, 0.4, 0.4]
                            ax2 = fig.add_axes([left, bottom, width, height])
                            ax2.plot(x[:], corrdata[:, k])
                            ax2.scatter(clen, corrdata[int(clen), k], color = 'red', s = 200)
                            if corrdata[2,k] >= 0.1: ax2.plot(x[2:int(clen)], y_fit, color = 'red')
                            ax2.tick_params(labelsize = 70, axis = 'both', which ='both', width = 5, length = 20)  
                            ax2.set_xlim(0,math.ceil(clen*1.5))
                            ax2.set_ylim(1e-2,1)
                            ax2.set_yscale('log') 
                            
                    j = 0
                    time = time + deltaava
    plt.subplots_adjust(left=0.15)
    plt.savefig(f"{rapportfolderpath}/corr/corr{nsimu}.pdf", format = "pdf") 
    plt.close('all')
    
def corrlength(folderpath, rapportfolderpath, iniava, deltaava, nbava, nsimu, L2, switch = 0, var = 0.1):

    npoints = int((nbava - iniava) / deltaava ) + 1
    
    clen = np.zeros((npoints, 2))
    avg = np.zeros((npoints))
    valavg = 0
    imin = 0 #To make the average computation start on a time different than iniava
    i = 0
    time = iniava
    indices = []
    if not switch:
        with open(f'{folderpath}/tflen_outputB.txt', "r") as f:
            for line in f :
                if not line.startswith('#'):
                    col = line.strip().split(" ")
                    clen[i][0] = int(col[0])
                    clen[i][1] = time
                    
                    if time < 10**8:
                        if time % 10**7 == 0:
                            indices.append(i)
                    elif time < 10**9:
                        if time % 10**8 == 0:
                            indices.append(i)
                    else:
                        if time % 10**9 == 0:
                            indices.append(i)
                    
                    i += 1
                    
                    if i > imin:
                        valavg += int(col[0])
                        avg[i - imin - 1] = valavg/(i - imin)
                    time += deltaava
                    
        if time < nbava: 
            clen = clen[:i, :]
            avg = avg[:i]     
    else: #if we want to change the limite to find the correlation length NEED  TO BE FIXED
        x2 = 0
        with open(f'{folderpath}/tf_outputB.txt', 'r') as f:
            for line in f :
                if not line.startswith('#') and not len(line.strip()) == 0:
                    col = line.strip().split(" ")
                    if abs(float(col[0])) <= var and x2 >= 2 and clen[i][0] == 0:
                        clen[i][0] = x2
                        clen[i][1] = time

                        valavg += x2
                        avg[i] = valavg / (i + 1)
                        i += 1
                        break
                    if x2 == int((L2 - 1)/4) and clen[i][0] == 0:
                        clen[i][0] = int((L2 - 1)/4)
                        clen[i][1] = time
                        valavg += int((L2 - 1)/4)
                        avg[i] = valavg / (i + 1)
                        i += 1
                        x2 = 0
                        time = time + deltaava
                        
                x2 += 1
                
    mvavglog = moving_avg(clen[indices, 0], 10)
    mvavg = moving_avg(clen[:, 0], 75)
    plt.figure(figsize=(30,30)) 
    plt.plot(clen[:, 1], clen[:, 0], linewidth = 10, label = 'data')
    plt.plot(clen[imin:, 1], avg[:], color = "r", linewidth = 10, label = 'avg')
    plt.plot(clen[:, 1], mvavg[:], color = 'orange', linewidth = 10, label = 'moving avg')
    plt.plot(clen[indices, 1], mvavglog[:], color = 'green', linewidth = 10, label ='moving avg log')
    plt.xlabel("$N_{ava}$", fontsize = 70)
    plt.ylabel(r'$\xi$', fontsize = 70, rotation = 0, labelpad=20)
    plt.tick_params(labelsize = 70, axis = 'both', which ='both', width = 5, length = 20) 
    plt.xscale("log")    
    plt.ylim(0,L2/4)
    plt.subplots_adjust(left=0.15)
    plt.legend(fontsize = 60)
    plt.savefig(f'{rapportfolderpath}/corrlength/corrlength{nsimu}.pdf', format = 'pdf')
    plt.close()
    
    return clen, avg
 
def corrlengthfit(folderpath, rapportfolderpath, L2, iniava, deltaava, nbava, nsimu, corrlen):
    time = iniava
    i = 0
    x2 = 0
    L22 = L2/2
    
    corrdata = np.zeros(int(L2/2))
    clenfit = np.zeros((len(corrlen),2))
    avgfit = np.zeros(len(corrlen))
    valavg = 0
    x = np.arange(L22)
    indices = []

    with open(f'{folderpath}/tf_outputB.txt', 'r') as f:
        for line in f :
            if not line.startswith('#') and not len(line.strip()) == 0:
                col = line.strip().split(" ")
                corrdata[x2] = float(col[0])    
                x2 += 1 
                
                if x2 == L2/2:  
                    if corrdata[2] >= 0.1:
                        if corrlen[i,0] == 2 :
                            popt, pcov = curve_fit(expfct, x[2:5], corrdata[2:5])
                        else:
                            try:
                                popt, pcov = curve_fit(expfct, x[2:int(corrlen[i,0])+1], corrdata[2:int(corrlen[i,0])+1]) #it overflows sometimes but still give normal values NEED FIX
                            except RuntimeError:
                                popt = 1,1                       
                        a, b = popt
                        clenfit[i,1] = 1/b
                        valavg += 1/b
                    else:
                        clenfit[i,1] = 1
                        valavg += 1
                    clenfit[i,0] = time
                    
                    if time < (iniava*10):
                        if time % iniava == 0:
                            indices.append(i)
                    elif time < (iniava*100):
                        if time % (iniava*10) == 0:
                            indices.append(i)
                    else:
                        if time % (iniava*100) == 0:
                            indices.append(i)
                    
                    avgfit[i] = valavg / (i + 1)
                    x2 = 0
                    i += 1
                    time = time + deltaava
                    
    mvavglog = moving_avg(clenfit[indices, 1], 5)
    mvavg = moving_avg(clenfit[:, 1], 75)
    plt.figure(figsize=(30,30)) 
    plt.plot(clenfit[:, 0], clenfit[:, 1], linewidth = 6, label = 'data')
    plt.plot(clenfit[:, 0], avgfit[:], color = "r", linewidth = 6, label = 'avg')
    plt.plot(clenfit[:, 0], mvavg[:], color = "orange", linewidth = 6, label = 'moving avg')
    """ plt.plot(clenfit[indices, 0], mvavglog[:], color = "green", linewidth = 6, label = 'moving avg log') """
    
    plt.xlabel("$N_{ava}$", fontsize = 70)
    plt.ylabel(r'$\xi$', fontsize = 70, rotation = 0)
    plt.tick_params(labelsize = 70, axis = 'both', which ='both', width = 5, length = 20) 
    plt.xscale("log")    
    plt.ylim(0,L2/4)
    plt.legend(fontsize = 60)
    plt.savefig(f'{rapportfolderpath}/corrlengthfit/corrlengthfit{nsimu}.pdf', format = 'pdf')
      
def propatime(folderpath, avatab, rapportfolderpath, L1, L2, nbins, nsimu): #PDF avalanche propagation time
    lenghtTab = L1 * L2
    
    data = []
    if os.path.exists(f"{folderpath}/deltaava_outputB.txt"):
        data = np.loadtxt(f"{folderpath}/deltaava_outputB.txt")
    else:
        data = avatab[:,5]
    histo, bins = np.histogram(data, bins = np.arange(max(data)))
    
    ndatafit, ndistloglog, nstat = mainfct(histo, lenghtTab, nbins)
    ndist = 10**ndistloglog
    
    plt.figure(figsize = (30,30))
    plt.plot(ndist[:,0],ndist[:,1],'ok-',linewidth=1,markersize=6,mec="k", mfc="none") 
    plt.xscale("log")
    plt.yscale("log")
    plt.xlabel("$T_{Prop}$", fontsize = 70)
    plt.ylabel("$P(T_{Prop})$", fontsize = 70, rotation = 0)
    plt.tick_params(labelsize = 70, axis = 'both', which ='both', width = 5, length = 20) 
    plt.subplots_adjust(left=0.15)
    plt.savefig(f"{rapportfolderpath}/timebava/timebava{nsimu}.pdf", format = "pdf")
    plt.close()
    
def Eavaslope(folderpath, rapportfolderpath, avatab, nsimu): #Slope of avalanche number through time
    Emax = 0
    Emin = 0
    data = np.array([])
    """ with open(f'{folderpath}/save_B.txt', 'r') as f :
        for line in f :
            match = re.match(r'(\d+\.\d+)  #zF', line)
            if match :
                Emax = round(float(match.group(1)))
                break
    
    for line in range(len(avatab)):
            if line == 0:
                Emin = round(float(avatab[line][0]))
                data = np.zeros(int(Emax-Emin) + 1)
            data[round(float(avatab[line][0])) - Emin] += 1 
    x = np.array(list(range(int(Emin), int(Emax) + 1)))"""   
         
    Emin = round(avatab[0][0])
    Emax = round(avatab[-1][0])
    for line in avatab[:,0]:
        data[round(line) - Emin] += 1
    x = np.arange(int(Emin), int(Emax) + 1)
    
    plt.figure(figsize = (30,30))
    plt.plot(x[:100], data[:100])
    plt.xlabel('$T_{E}$', fontsize = 70)
    plt.ylabel('$N_{ava}$', fontsize = 70, rotation = 0,)
    plt.tick_params(labelsize = 70, axis = 'both', which ='both', width = 5, length = 20) 
    plt.subplots_adjust(left = 0.15)
    plt.savefig(f'{rapportfolderpath}/Eavaslope/Eavaslope{nsimu}.pdf', format = 'pdf')
    plt.close()


def gaussfct(x,A,x0,sigma):
    return A * np.exp(-(x - x0)**2/(2 * sigma**2))

def PDFNava(avatab, rapportfolderpath, L1, L2,nsimu): #PDF nb ava for dz = 1
    S = L1 * L2

    data, data1, data2 = [], [], []
    nbava, nbava1, nbava2 = 0, 0, 0
    Emin = np.min(avatab[0][0])
    
    for line in range(len(avatab)):
        if (float(avatab[line][0]) - Emin ) < 1:
            nbava +=1
            if avatab[line][1] > 10: nbava1 += 1
            if avatab[line][1] > 100: nbava2 += 1
        else:
            data.append(nbava)
            data1.append(nbava1)
            data2.append(nbava2)
            nbava = 1
            nbava1 = 1  if avatab[line][1] > 10 else 0
            nbava2 = 1 if avatab[line][1] > 100 else 0
            Emin = float(avatab[line][0])

    histo , bins = np.histogram(data[1:], 12)
    histo = histo / np.sum(histo)
    histo1 , bins1 = np.histogram(data1[1:], 12)
    histo1 = histo1 / np.sum(histo1)
    histo2 , bins2 = np.histogram(data2[1:], 12)
    histo2 = histo2 / np.sum(histo2)
    
    f, (ax, ax2) = plt.subplots(1, 2, sharey=True, facecolor='w', figsize = (30,30))
    
    NCURVES = 3 
    cmap = plt.cm.get_cmap('YlOrBr')
    colors = [cmap(1 - i / (NCURVES + 2)) for i in range(NCURVES + 2)]
    
    
    if np.mean(data) > 1:
        try: 
            params, covariance = curve_fit(gaussfct, bins[:-1], histo, p0 = [np.max(histo), np.mean(data), np.std(data)])
            a, mean, std = params
            ax.plot(bins[:-1], gaussfct(bins[:-1], *params), color = 'k', linestyle = '--',  linewidth=10, label = r'$\mu$'+f' = {mean:.2f}\n' + r'$\sigma$' + f' = {std:.2f}')
            ax2.plot(bins[:-1], gaussfct(bins[:-1], *params), color = 'k', linestyle = '--',  linewidth=10, label = r'$\mu$'+f' = {mean:.2f}\n' + r'$\sigma$' + f' = {std:.2f}')
        except RuntimeError as e:
            pass
            
    ax.plot(bins[:-1], histo, color = colors[0],  linewidth=10, label ='$> 1$')
    ax2.plot(bins[:-1], histo, color = colors[0],  linewidth=10, label ='$> 1$') 
    
    if np.mean(data1) > 1:
        try:
            params1, covariance1 = curve_fit(gaussfct, bins1[:-1], histo1, p0 = [np.max(histo1), np.mean(data1), np.std(data1)])
            a1, mean1 , std1 = params1
            ax.plot(bins1[:-1], gaussfct(bins1[:-1], *params1), color = 'k', linestyle = '--',  linewidth=10, label = r'$\mu$'+f' = {mean1:.2f}\n' + r'$\sigma$' + f' = {std1:.2f}')
            ax2.plot(bins1[:-1], gaussfct(bins1[:-1], *params1), color = 'k', linestyle = '--',  linewidth=10, label = r'$\mu$'+f' = {mean1:.2f}\n' + r'$\sigma$' + f' = {std1:.2f}')
        except RuntimeError as e:
            pass
    ax.plot(bins1[:-1], histo1, color = colors[1],  linewidth=10, label ='$> 10$')
    ax2.plot(bins1[:-1], histo1, color = colors[1],  linewidth=10, label = '$> 10$')
    
    if np.mean(data2) > 1:
        try:
            params2, covariance2 = curve_fit(gaussfct, bins2[:-1], histo2, p0 = [np.max(histo2), np.mean(data2), np.std(data2)])
            a2, mean2 , std2 = params2
            ax.plot(bins2[:-1], gaussfct(bins2[:-1], *params2), color = 'k', linestyle = '--',  linewidth=10, label = r'$\mu$'+f' = {mean2:.2f}\n' + r'$\sigma$' + f' = {std2:.2f}')
            ax2.plot(bins2[:-1], gaussfct(bins2[:-1], *params2), color = 'k', linestyle = '--',  linewidth=10, label = r'$\mu$'+f' = {mean2:.2f}\n' + r'$\sigma$' + f' = {std2:.2f}')
        except RuntimeError as e:
            pass
    ax.plot(bins2[:-1], histo2, color = colors[2],  linewidth=10, label ='$> 100$')
    ax2.plot(bins2[:-1], histo2, color = colors[2],  linewidth=10, label ='$> 100$')
    
    ax.spines['right'].set_visible(False)
    ax2.spines['left'].set_visible(False)
    axlimmin = np.min(bins2[:-1]) - np.min(bins2[:-1])//10
    if axlimmin < 0 : axlimmin = 0
    ax.set_xlim(axlimmin, np.max(bins1[:-1]) + np.max(bins1[:-1])//10)
    ax2.set_xlim(np.min(bins[:-1]) - np.min(bins[:-1])//10, np.max(bins[:-1]) + np.max(bins[:-1])//10)

    ax.yaxis.tick_left()
    ax2.yaxis.tick_right()
    
    ax.tick_params(labelright=False, labelsize = 70)
    ax2.tick_params(labelleft=False, labelsize = 70)
    
    ax.set_ylabel('$P(N_{ava})$', rotation=0, fontsize=70, labelpad=10)
    ax.set_xlabel('$N_{ava}$', fontsize=70)
    ax2.set_xlabel('$N_{ava}$', fontsize=70)
    
    
    
    d = .015  # how big to make the diagonal lines in axes coordinates
    # arguments to pass plot, just so we don't keep repeating them
    kwargs = dict(transform=ax.transAxes, color='k', clip_on=False)
    ax.plot((1-d, 1+d), (-d, +d), **kwargs)
    ax.plot((1-d, 1+d), (1-d, 1+d), **kwargs)
    ax.legend(fontsize = 60, title = 'Size', loc = 'upper left')

    kwargs.update(transform=ax2.transAxes)  # switch to the bottom axes
    ax2.plot((-d, +d), (1-d, 1+d), **kwargs)
    ax2.plot((-d, +d), (-d, +d), **kwargs)
    plt.subplots_adjust(left = 0.15)
    plt.savefig(f'{rapportfolderpath}/PDFNava/PDFNava{nsimu}.pdf', format = 'pdf')
    plt.close('all')

def PDFtbava(avatab, rapportfolderpath, L1, L2, nbins, nsimu): #PDF time between avalanches (Energy)
    S = L1 * L2
    lengthtab = 1000

    Emax = max(avatab[:, 3])
    Emin = min(avatab[:, 3])
    
    lbins = (Emax - Emin)/lengthtab
    
    histo = np.histogram(avatab[:, 3], bins=np.linspace(Emin, Emax, lengthtab + 1))[0] / len(avatab)
    histo1 = np.histogram(avatab[avatab[:, 1] >=  10][:, 3], bins=np.linspace(Emin, Emax, lengthtab + 1))[0] / len(avatab)
    histo2 = np.histogram(avatab[avatab[:, 1] >= 100][:, 3], bins=np.linspace(Emin, Emax, lengthtab + 1))[0] / len(avatab)

    lbinslog = np.log10(Emax - Emin + 1)/nbins
    x_bins = 10 ** (np.arange(nbins) * lbinslog) - 1
    
    dist, dist1, dist2 = [], [], []
    for x1, x2 in zip(x_bins[:-1], x_bins[1:]):
        x1p = int(x1//lbins)
        x2p = int(x2//lbins)
        sum_histo = np.sum(histo[x1p:x2p])
        sum_histo1 = np.sum(histo1[x1p:x2p])
        sum_histo2 = np.sum(histo2[x1p:x2p])
        if sum_histo != 0: dist.append([x1, sum_histo])
        if sum_histo1 != 0: dist1.append([x1, sum_histo1])
        if sum_histo2 != 0: dist2.append([x1, sum_histo2])
    
    dist, dist1, dist2 = np.array(dist), np.array(dist1), np.array(dist2)
    plt.figure(figsize = (30,30))
    
    NCURVES = 3 
    cmap = plt.cm.get_cmap('YlOrBr')
    colors = [cmap(1 - i / (NCURVES + 2)) for i in range(NCURVES + 2)]
    
    if len(dist) > 5 :
        plt.plot(dist[:, 0], dist[:, 1], 'o-', color = colors[0], linewidth=10,markersize=6,mec="k", mfc="none", label = '$> 1$')
        try:
            popt, pcov = curve_fit(expfct, dist[[4,-2],0], dist[[4,-2],1])
            a, b = popt
            y_fit = expfct(dist[:,0], *popt)
            plt.plot(dist[:, 0], y_fit, color = 'k', linestyle = '--', linewidth=10, label = r'$\tau$'+ f' = {1/b:.2e}')
        except TypeError or IndexError or RuntimeError:
            print("Fit will not be plotted")
            pass
    
    if len(dist1) > 5:
        plt.plot(dist1[:, 0], dist1[:, 1], '^-', color = colors[1], linewidth=10, markersize=6, mec="k", mfc="none", label = '$> 10$')
        try:
            popt1, pcov1 = curve_fit(expfct, dist1[[4,-2],0], dist1[[4,-2],1])
            a1, b1 = popt1
            y_fit1 = expfct(dist1[:,0], *popt1)
            plt.plot(dist1[:, 0], y_fit1, color = 'k', linestyle = '--',  linewidth=10, label = r'$\tau$'+ f' = {1/b1:.2e}')
        except TypeError or IndexError or RuntimeError:
            print("Fit will not be plotted")
            pass
        
    if len(dist2) > 5:
        plt.plot(dist2[:, 0], dist2[:, 1], 'd-', color = colors[2], linewidth=10, markersize=6, mec="k", mfc="none", label = '$> 100$' )
        try: 
            popt2, pcov2 = curve_fit(expfct, dist2[[4,-2],0], dist2[[4,-2],1])
            a2, b2 = popt2
            y_fit2 = expfct(dist2[:,0], *popt2)
            plt.plot(dist2[:, 0], y_fit2, color = 'k', linestyle = '--',  linewidth=10, label = r'$\tau$'+ f' = {1/b2:.2e}')
        except TypeError or IndexError or RuntimeError:
            print("Fit will not be plotted")
            pass
      
    plt.xlabel('$T_{E}$', fontsize = 70)
    plt.ylabel('$P(T_{E})$', fontsize = 70, rotation = 0, labelpad=20)
    plt.tick_params(labelsize = 70)
    plt.yscale('log')
    plt.tick_params(labelsize = 70, axis = 'both', which ='both', width = 5, length = 20) 
    plt.subplots_adjust(left=0.15)
    plt.legend(fontsize = 60, title = 'Size')
    plt.savefig(f'{rapportfolderpath}/PDFtbava/PDFtbava{nsimu}.pdf', format = 'pdf')
    plt.close()
    
def PDFEdissip(avatab, rapportfolderpath, nbins, nsimu): #PDF Tps propa ava
    Smax = int(max(avatab[:, 4]))
    """ histo = np.zeros(Smax + 1)
    for line in range(len(avatab)):
        histo[int(avatab[line, 4])] += 1 """
        
    histo , bins= np.histogram(avatab[:,4], bins = np.arange(Smax))
    
    ndatafit, ndistloglog, nstat = mainfct(histo, Smax , nbins)
    ndist = 10**ndistloglog
    plt.figure(figsize = (30,30))
    plt.plot(ndist[:,0], ndist[:,1],'ok-',linewidth=1,markersize=6,mec="k", mfc="none") 
    plt.xscale("log")
    plt.yscale("log")
    plt.xlabel('$E_{loss}$', fontsize=70)
    plt.ylabel('$P(E_{loss})$', fontsize=70, rotation = 0, labelpad=20)
    plt.tick_params(labelsize = 70, axis = 'both', which ='both', width = 5, length = 20) 
    plt.subplots_adjust(left=0.15)
    plt.savefig(f'{rapportfolderpath}/Edissip/Edissip{nsimu}.pdf', format = 'pdf')
    plt.close()
    
def density(avatab, rapportfolderpath, L1, L2, nsimu):
    
    sys = np.zeros((L1,L2))
    for line in avatab[:, 2]:
        x1, x2 = coorno(line, L1)
        sys[int(x1),int(x2)] += 1
    
    size1 = 15
    size2 = int(size1 * L1/L2)  

    plt.figure(figsize = (size1 ,size2), dpi = 1200) 

    plt.imshow(sys[:,:], norm = mcolors.LogNorm(vmin = np.min(sys), vmax = np.max(sys)), cmap = 'YlOrBr')
    plt.axis('off')
    plt.colorbar(pad = 0.005, aspect = 10)
    plt.savefig(f'{rapportfolderpath}/Density/Density{nsimu}.pdf', format = 'pdf')
    plt.close()