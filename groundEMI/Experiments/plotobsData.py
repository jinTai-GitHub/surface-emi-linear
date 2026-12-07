import numpy as np
import matplotlib.pyplot as plt
import matplotlib.cm as cm
import matplotlib.colors as mcolors
import matplotlib as mpl
from matplotlib.colors import Normalize
def plotObsData(xCoord, yCoord, obsData, figSize =(12,16), title=None,  filename='obsData.png', saveFlag=False, labelx ="X(m)", labely="Y(m)", labelv = 'IP (ppm)',invertY=False,invertX=False):
    levelsN = 100
    cmap = cm.get_cmap('RdBu_r',levelsN)
    newCmap = cmap(np.linspace(0,1,256))#色标分片
    cmap = mcolors.ListedColormap(newCmap[50:200])#截取(去掉太红太蓝的)
    vmin = np.min(np.real(obsData))
    vmax = np.max(np.real(obsData))
    norm = Normalize(vmin = vmin,vmax = vmax)
    layerN = np.size(obsData,0)
    xGrid, yGrid=np.meshgrid(xCoord, yCoord)
    fig = plt.figure(figsize=figSize, dpi= 600)
    axs=[]
    for idx in range(layerN):
        axs.append(fig.add_subplot((layerN+1)//2 , 2, idx+1)) 
        acf1 = axs[idx].contourf(xGrid,yGrid, np.real(obsData[idx]), levels=levelsN,norm=norm, cmap=cmap) #颜色
        fig.colorbar(acf1, ax=axs[idx],label= labelv)
        if(invertY):
            axs[idx].invert_yaxis()
        if(invertX):
            axs[idx].invert_xaxis()
        axs[idx].set_xlabel(labelx), axs[idx].set_ylabel(labely)
    if title :
        plt.suptitle(title)
    if(saveFlag):
        plt.savefig(filename,bbox_inches = 'tight')
    plt.show()

def plotModel(xCoord, yCoord, obsData, figSize =(12,16),title=None, filename='SaveModel.png', saveFlag=False, label = r'$\chi $'):
    layerN = np.size(obsData,0)
    xGrid, yGrid=np.meshgrid(xCoord, yCoord)

    levelsN = 100
    cmap = cm.get_cmap('RdBu_r',levelsN)
    newCmap = cmap(np.linspace(0,1,256))#色标分片
    cmap = mcolors.ListedColormap(newCmap[50:200])#截取(去掉太红太蓝的)
    vmin = np.min(np.real(obsData))
    vmax = np.max(np.real(obsData))
    norm = Normalize(vmin = vmin,vmax = vmax)
    fig = plt.figure(figsize=figSize, dpi= 600)

    axs = []
    for idx in range(layerN):
        axs.append(fig.add_subplot((layerN+1)//2 , 2, idx+1))
        acf1 = axs[idx].contourf(xGrid,yGrid, np.real(obsData[idx]), levels=levelsN,norm=norm, cmap=cmap) #颜色
        # fig.colorbar(acf1, ax=axs[idx],label= r'$\chi $')

        axs[idx].invert_yaxis()
        axs[idx].set_xlabel("X(m)"), axs[idx].set_ylabel("Z(m)")
    #前面子图的总宽度 为 全部宽度的 0.9；剩下的0.1用来放置colorbar
    fig.subplots_adjust(right=0.9)
    #colorbar 左 下 宽 高 
    l = 0.92
    b = 0.33
    w = 0.015
    h = 0.45
    #对应 l,b,w,h；设置colorbar位置；
    rect = [l,b,w,h] 
    cbar_ax = fig.add_axes(rect) 
    fig.colorbar(mpl.cm.ScalarMappable(norm=norm, cmap=cmap), cax=cbar_ax, label=label)
    if title :
        plt.suptitle(title)
    # fig.colorbar(acf1, ax=axs, shrink=0.5)
    if(saveFlag):
        plt.savefig(filename,bbox_inches = 'tight')
    plt.show()


def plot_DifferColorBar(xCoord, yCoord, obsData, figSize =(12,16), title=None, filename='obsData.png', saveFlag=False, labelx ="X(m)", labely="Y(m)", labelv = 'IP (ppm)',invertY=False,invertX=False):
    levelsN = 100
    cmap = cm.get_cmap('RdBu_r',levelsN)
    newCmap = cmap(np.linspace(0,1,256))#色标分片
    cmap = mcolors.ListedColormap(newCmap[50:200])#截取(去掉太红太蓝的)
    vmin = np.min(np.real(obsData))
    vmax = np.max(np.real(obsData))
    norm = Normalize(vmin = vmin,vmax = vmax)
    layerN = np.size(obsData,0)
    xGrid, yGrid=np.meshgrid(xCoord, yCoord)
    fig = plt.figure(figsize=figSize, dpi= 600)
    axs=[]
    for idx in range(layerN):
        axs.append(fig.add_subplot((layerN+1)//2 , 2, idx+1)) 
        acf1 = axs[idx].contourf(xGrid,yGrid, np.real(obsData[idx]), levels=levelsN, cmap=cmap) #颜色
        fig.colorbar(acf1, ax=axs[idx],label= labelv)
        if(invertY):
            axs[idx].invert_yaxis()
        if(invertX):
            axs[idx].invert_xaxis()
        axs[idx].set_xlabel(labelx), axs[idx].set_ylabel(labely)
    if title :
        plt.suptitle(title)
    if(saveFlag):
        plt.savefig(filename,bbox_inches = 'tight')
    plt.show()