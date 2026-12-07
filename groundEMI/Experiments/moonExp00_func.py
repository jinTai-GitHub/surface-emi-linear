# -*- coding: utf-8 -*-
# 实验1 仅仅使用地表数据进行反演 ，不使用井数据
import sys,os
import time
import pickle
import pyvista as pv
import numpy as np
import matplotlib.pyplot as plt
import matplotlib as mpl
import matplotlib.cm as cm
import matplotlib.colors as mcolors
import warnings
np.random.seed(123)
FILEPATH = os.path.dirname(os.path.abspath(__file__))
sys.path.append(FILEPATH+"/../")
import scienceplots # 科研绘图风格包
from mplfonts import use_font
plt.rc('font', family='Times New Roman')
use_font('Noto Serif CJK SC')
plt.rcParams['axes.unicode_minus'] = False
mpl.rcParams['mathtext.fontset'] = 'cm'  # 使用 Computer Modern 字体集
mpl.rcParams['mathtext.rm'] = 'Times New Roman'  # 正常字体
mpl.rcParams['mathtext.it'] = 'Times New Roman:italic'  # 斜体
mpl.rcParams['mathtext.bf'] = 'Times New Roman:bold'  # 粗体
mpl.rcParams['mathtext.sf'] = 'Times New Roman'  # 数学符号

def custom_thousand_sep(x, pos):
    return f"{x:,.0f}".replace(',', ' ')# 使用逗号格式化后替换为空格
def mySetAxLabelFontFamily(ax, fontFamily='Times New Roman'):
    x1_label = ax.get_xticklabels() 
    [x1_label_temp.set_fontname(fontFamily) for x1_label_temp in x1_label]
    y1_label = ax.get_yticklabels() 
    [y1_label_temp.set_fontname(fontFamily) for y1_label_temp in y1_label]

configDict={
    'HCP':0,
    'PERPx':1,
    'WallHCP':2,
    'WallPERPx':3,
    'Grav_Uz_simple':10,
    'Ux':11,
    'Uy':12,
    'Uz':13,
    'Uxx':20,
    'Uyy':21,
    'Uzz':22,
    'Uxy':23,
    'Uxz':24,
    'Uyz':25
}
def unitConvert(dataIn, unitIn, unitOut):
    if unitIn == "std": # 标准单位 m/s^2 
        dataSTD = dataIn
    elif unitIn == "Gal": # 高斯单位 1 Gal = 0.01 m/s^2 = 1 cm/s^2
        dataSTD = dataIn*1e-2
    elif unitIn == "mGal":
        dataSTD = dataIn*1e-5
    elif unitIn == "uGal":
        dataSTD = dataIn*1e-8
    elif unitIn == "PPM":
        dataSTD = dataIn*1e-6
    else:
        print("unitIn error")
    if unitOut == "std":
        dataOut = dataSTD
    elif unitOut == "Gal":
        dataOut = dataSTD*1e2
    elif unitOut == "mGal":
        dataOut = dataSTD*1e5
    elif unitOut == "uGal":
        dataOut = dataSTD*1e8
    elif unitOut == "PPM":
        dataOut = dataSTD*1e6
    else:
        print("unitOut error")
    return dataOut

def assignCube(gravMod, cubeRange, zCoord, yCoord, xCoord, cubeValue):
    zSt = np.where(zCoord>=cubeRange[0])[0][0]
    zEd = np.where(zCoord>=cubeRange[1])[0][0]
    ySt = np.where(yCoord>=cubeRange[2])[0][0]
    yEd = np.where(yCoord>=cubeRange[3])[0][0]
    xSt = np.where(xCoord>=cubeRange[4])[0][0]
    xEd = np.where(xCoord>=cubeRange[5])[0][0]
    gravMod[zSt:zEd,ySt:yEd,xSt:xEd] = cubeValue+0.0j
    print(f"range ZYX: {zCoord[zSt]}-{zCoord[zEd]},{yCoord[ySt]}-{yCoord[yEd]},{xCoord[xSt]}-{xCoord[xEd]}")


def plotDisWeight(yCoord, zCoord, sLocy, sLocz,  saveFile):
    ySize = len(yCoord)-1
    zSize = len(zCoord)-1
    lineNum = len(sLocy)
    disWeight = np.zeros((ySize, zSize),dtype=np.float64)
    alphaWeight = np.zeros((ySize, zSize),dtype=np.float64)
    DepthWeight = np.zeros((ySize, zSize),dtype=np.float64)
    disVec = np.zeros(lineNum, dtype=np.float64)
    DepthVec = np.zeros(lineNum, dtype=np.float64)
    beta=1.0
    powerR = 4.0
    zMax = zCoord[-1]
    for idy in range(ySize):
        ylocCell = 0.5*yCoord[idy]+0.5*yCoord[idy+1]
        for idz in range(zSize):
            zlocCell = 0.5*zCoord[idz]+0.5*zCoord[idz+1]
            for idc in range(lineNum):
                r = 100+ np.sqrt((sLocy[idc]-ylocCell)**2 + (sLocz[idc]-zlocCell)**2)
                disVec[idc] = 1/r**powerR 
                DepthVec[idc] = np.power(r, powerR)
            disWeight[idy, idz] = np.power(np.sum(disVec), beta)
            DepthWeight[idy, idz] = np.power(np.sum(DepthVec), beta)
            alphaWeight[idy, idz] = np.power(zlocCell/(zMax), 1)
    lambdaW = np.linalg.norm(disWeight, 'fro')/np.linalg.norm(DepthWeight, 'fro')
    # alphaWeight =0
    disWeight = disWeight*(1-alphaWeight) + lambdaW*DepthWeight*alphaWeight
    plt.figure()
    figMore, axMore = plt.subplots(1, 1, figsize=(3, 3), num='grav gz field', sharex=False, sharey=False, constrained_layout=False)
    figMore.set_dpi(300)
    figMore.subplots_adjust(right=0.9)
    coutourLevel=100
    cmap = cm.get_cmap('RdBu_r',coutourLevel)
    newCmap = cmap(np.linspace(0,1,256))#色标分片
    cmap = mcolors.ListedColormap(newCmap[5:250])#截取(去掉太红太蓝的)
    plotDisWX = 0.5*yCoord[1:]+0.5*yCoord[0:-1]
    plotDisWZ = 0.5*zCoord[1:]+0.5*zCoord[0:-1]
    im = axMore.contourf(plotDisWX, plotDisWZ, np.log10(disWeight).T, coutourLevel,cmap=cmap)
    axMore.scatter(sLocy, sLocz, c='k', marker='o')
    axMore.set_xlabel('y(m)')
    axMore.set_ylabel('z(m)')
    axMore.invert_yaxis()
    axMore.set_title('disWeight')
    cbar_ax = figMore.add_axes([0.91, 0.15, 0.02, 0.7])
    figMore.colorbar(im, cax=cbar_ax)
    figMore.savefig(saveFile, bbox_inches='tight', dpi=300)
    plt.close()
    print(f"save figure to {saveFile}")

def plotObsData(plotx, ploty, valAx1, valAx2, saveFile, dpi=300):
    # 创建一个新绘图
    # plt.figure()
    valForClb = valAx1.copy()
    valForClb[0, 0] =  min(np.min(valAx1), np.min(valAx2))
    valForClb[-1, -1] = max(np.max(valAx1), np.max(valAx2))
    minVal = np.min(np.min(valForClb))
    maxVal = np.max(np.max(valForClb))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7, 3), num='grav gz field', sharex=False, sharey=False, constrained_layout=False)
    fig.set_dpi(300)
    fig.subplots_adjust(right=0.9)
    fig.subplots_adjust(wspace=0.3, hspace=0.3)#设置子图之间的间距
    coutourLevel=100
    cmap = cm.get_cmap('RdBu_r',coutourLevel)
    newCmap = cmap(np.linspace(0,1,256))#色标分片
    cmap = mcolors.ListedColormap(newCmap[5:250])#截取(去掉太红太蓝的)
    normData = mpl.colors.Normalize(vmin=minVal, vmax=maxVal)
    acf_clb = ax1.contourf(ploty, plotx, valForClb, coutourLevel, cmap=cmap, norm=normData)

    acf_ax1 = ax1.contourf(ploty, plotx, valAx1, coutourLevel, cmap=cmap, norm=normData)
    ax1.set_xlim([ploty[0], ploty[-1]])
    # ax1.set_ylim([-2500, 2500])
    ax1.set_xlabel('Y(m)')
    ax1.set_ylabel('X(m)')
    ax1.set_title('observed data')

    acf_ax2 = ax2.contourf(ploty, plotx, valAx2, coutourLevel,cmap=cmap, norm=normData)
    ax2.set_xlim([ploty[0], ploty[-1]])
    # ax2.set_ylim([-2500, 2500])
    ax2.set_xlabel('Y(m)')
    # ax2.set_ylabel('X(m)')
    ax2.set_title('reconstructed data')
    position = fig.add_axes([0.92, 0.15, 0.015, .67 ]) #位置[x, y, Dx,Dy]
    formatter = mpl.ticker.StrMethodFormatter('{x:.1f}')
    cb = fig.colorbar(acf_clb, cax=position,format=formatter, orientation='vertical',)
    cb.ax.tick_params(labelsize=12)  #设置色标刻度字体大小。
    cb.set_label(r'PPM',
                fontdict={'family' : 'Times New Roman',
                        'color'  : 'black',
                        'weight' : 'normal',
                        'size'   : 14,}) #设置colorbar的标签字体及其大小
    fig.savefig(saveFile, bbox_inches='tight', dpi=dpi)
    plt.close()
    print(f"save figure to {saveFile}")

#plot relativeError
def plotRelError(plotx, ploty, valAx1_base, valAx2, saveFile,dpi=300):
        # 创建一个新绘图
    RelativeError = np.abs(valAx1_base-valAx2)
    plt.figure()
    fig, (ax1) = plt.subplots(1, 1, figsize=(3, 3), num='grav gz field', sharex=False, sharey=False, constrained_layout=False)
    fig.set_dpi(300)
    fig.subplots_adjust(right=0.9)
    fig.subplots_adjust(wspace=0.3, hspace=0.3)#设置子图之间的间距
    coutourLevel=100
    cmap = cm.get_cmap('RdBu_r',coutourLevel)
    newCmap = cmap(np.linspace(0,1,256))#色标分片
    cmap = mcolors.ListedColormap(newCmap[5:250])#截取(去掉太红太蓝的)

    acf_ax1 = ax1.contourf(ploty, plotx, RelativeError, coutourLevel, cmap=cmap)
    ax1.set_xlim([ploty[0],ploty[-1]])
    # ax1.set_ylim([-2500, 2500])
    ax1.set_xlabel('Y(m)')
    ax1.set_ylabel('X(m)')
    ax1.set_title('absolute error')

    position = fig.add_axes([0.92, 0.15, 0.015, .67 ]) #位置[x, y, Dx,Dy]
    formatter = mpl.ticker.StrMethodFormatter('{x:.1f}')
    cb = fig.colorbar(acf_ax1, cax=position,format=formatter, orientation='vertical',)
    cb.ax.tick_params(labelsize=12)  #设置色标刻度字体大小。
    cb.set_label(r'PPM',
                fontdict={'family' : 'Times New Roman',
                        'color'  : 'black',
                        'weight' : 'normal',
                        'size'   : 14,}) #设置colorbar的标签字体及其大小
    fig.savefig(saveFile, bbox_inches='tight', dpi=dpi)
    plt.close()
    print(f"save figure to {saveFile}")


def saveVTKFile(xCoord, yCoord, zCoord, origingravMod, invMod, saveFile):
    spacing = (xCoord[1]-xCoord[0], yCoord[1]-yCoord[0], zCoord[1]-zCoord[0])
    dimensions=(invMod.shape[2]+1, invMod.shape[1]+1, invMod.shape[0]+1)
    origin = (xCoord[0]-spacing[2]/2,
              yCoord[0]-spacing[2]/2,
              zCoord[0])
    print(f"dimensions: {dimensions}, spacing: {spacing}, origin: {origin}")
    # origin = (0,0,0)
    origingravMod = origingravMod.swapaxes(0,2)
    invMod = invMod.swapaxes(0,2)
    grid = pv.ImageData(dimensions=dimensions, spacing=spacing, origin=origin)
    grid['synthetic'] = np.real(origingravMod).flatten(order='F')
    grid['invModel'] =  np.real(invMod).flatten(order='F')
    grid.save(saveFile)
    print(f"save VTK file to {saveFile}")

def plotInvModSlice(xCoordBound, yCoordBound, plotXList, plotYList, modSlice, saveFile,dpi=300):
    # print(f"plotInvModSlice: xCoord:{xCoordBound.shape}, zCoord:{yCoordBound.shape}, modSlice:{modSlice.shape}, dtype:{modSlice.dtype}")
    with plt.style.context(['science','high-contrast',  'no-latex',]):
        plt.figure()
        fig, ax1 = plt.subplots(1, 1, figsize=(7, 3), num='grav gz field')
        fig.set_dpi(300)
        fig.subplots_adjust(right=0.9)
        coutourLevel=100
        cmap = cm.get_cmap('RdBu_r',coutourLevel)
        # newCmap = cmap(np.linspace(0,1,256))#色标分片
        # cmap = mcolors.ListedColormap(newCmap[5:250])#截取(去掉太红太蓝的)
        absMax = 0.5*np.max(np.abs(1000*modSlice))
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            im_clb = ax1.pcolor(xCoordBound, yCoordBound, 1000*modSlice, edgecolors='white', linewidths=0.01, cmap=cmap, vmax=absMax,vmin=-absMax)
        for idx in range(len(plotXList)):
            ax1.plot(plotXList[idx], plotYList[idx], 'k', linewidth=1.0)
        ax1.annotate('(a)', xy=(-15.5,1), xytext=(-15.5,1),xycoords='data', color='black', fontsize=14,)
        ax1.set_xlim([-16, 16])
        ax1.set_ylim([yCoordBound[0], yCoordBound[-1]])
        ax1.invert_yaxis()
        ax1.tick_params(axis='both', which='major', labelsize=14)
        mySetAxLabelFontFamily(ax1,'Times New Roman')
        position = fig.add_axes([0.92, 0.15, 0.02, .7 ]) #位置[x, y, Dx,Dy]
  
        formatter = mpl.ticker.FuncFormatter(custom_thousand_sep)
        cb = fig.colorbar(im_clb, cax=position,format=formatter, orientation='vertical',)
        cb.ax.tick_params(labelsize=14)  #设置色标刻度字体大小。
        #设置colorbar的标签字体及其大小
        # cb.set_label(r'g$\cdot$cm$^{-3}$',fontdict={'family' : 'Times New Roman','color'  : 'black','weight' : 'normal','size'   : 14,}) #侧面
        ax1.minorticks_off()
        cb.minorticks_off()
    ax1.set_xlabel(r'长度$/\mathrm{m}$',fontdict={'family' : 'Noto Serif CJK SC','color': 'black','weight': 'normal','size': 14,})
    ax1.set_ylabel(r'深度$/\mathrm{m}$',fontdict={'family' : 'Noto Serif CJK SC','color': 'black','weight': 'normal','size': 14,})
    cb.set_label(r'磁化率'+r'$/10^{-3} \mathrm{SI}$', fontdict={'family' : 'Noto Serif CJK SC','color': 'black','weight': 'normal','size': 14,},) #顶部
    fig.savefig(saveFile, bbox_inches='tight', dpi=dpi)
    plt.close()


if __name__ == "__main__":
    pass