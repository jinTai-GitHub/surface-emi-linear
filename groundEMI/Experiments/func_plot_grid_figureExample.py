# -*- coding: utf-8 -*-
# 用来绘制网格化的复杂图片
import sys,os
import time
import pickle
import pyvista as pv
import numpy as np
import matplotlib.pyplot as plt
import matplotlib as mpl
import matplotlib.cm as cm
import matplotlib.colors as mcolors
from matplotlib.colors import ListedColormap, LinearSegmentedColormap
from matplotlib.gridspec import GridSpec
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


def plot12config(xCoord, yCoord, obs, recons, filename, dpi=300):
    (configNum, ySize, xSize) = np.shape(obs)
    obs*=1e6
    recons*=1e6
    print(f"configNum: {configNum}, ySize: {ySize}, xSize: {xSize}")
    configNames = [r'$\mathrm{HCP}3.0$', r'$\mathrm{PERPx}3.1$', r'$\mathrm{HCP}6.0$', r'$\mathrm{PERPx}6.1$']
    xlim = [-25,25]
    ylim = [-10,10]
    yFigureSize = ylim[1]-ylim[0]
    xFigureSize = xlim[1]-xlim[0]
    vMax1 = np.max(np.abs(obs))
    vMax2 = np.max(np.abs(recons))
    vMax = max(vMax1, vMax2)
    vMin = -vMax
    error = np.abs(obs-recons)
    vMaxE = np.max(error)
    vMinE = 0
    figSizeScale=1.5
    with plt.style.context(['science','high-contrast',  'no-latex',]):
        plt.figure()
        fig, _ = plt.subplots(figsize=(figSizeScale*xFigureSize/5, figSizeScale*yFigureSize/5), dpi=100)
        _.remove() # 移除默认创建的Axes,也可以像上面那样，直接不接收
        fig.subplots_adjust(right=0.9, left=0.1, top=0.9, bottom=0.1, hspace=0.35, wspace=0.1)
        coutourLevel=100
        cmap = cm.get_cmap('RdBu_r',coutourLevel)
        norm = mpl.colors.Normalize(vmin=vMin, vmax=vMax)
        ErrorCmap = cm.get_cmap('RdBu_r',coutourLevel)
        newcolors=ErrorCmap(np.linspace(0, 1, 256))
        ErrorCmap = ListedColormap(newcolors[125:255])
        errorNorm = mpl.colors.Normalize(vmin=vMinE, vmax=vMaxE)
        gs = fig.add_gridspec(ncols=17, nrows=8)
        gsDouble = fig.add_gridspec(ncols=17*5, nrows=8*2)
        axs=[]
        axsNames=['(a)','(b)','(c)',
                  '(d)','(e)','(f)',
                  '(g)','(h)','(i)',
                  '(j)','(k)','(l)']
        for idc in range(configNum):
            axs.append(fig.add_subplot(gs[idc*2:idc*2+2, 0:5]))
            axs.append(fig.add_subplot(gs[idc*2:idc*2+2, 5:10]))
            axs.append(fig.add_subplot(gs[idc*2:idc*2+2, 11:16]))
        clb_ax1 = fig.add_subplot(gsDouble[1:, 10*5])
        clb_ax2 = fig.add_subplot(gsDouble[0:, 16*5])
        def custom_thousand_sep(x, pos):
            return f"{x:,.0f}".replace(',', ' ')# 使用逗号格式化后替换为空格
        formatter = mpl.ticker.FuncFormatter(custom_thousand_sep)
        cb1 = fig.colorbar(mpl.cm.ScalarMappable(norm=norm, cmap=cmap), cax=clb_ax1, orientation='vertical', format=formatter)
        cb2 = fig.colorbar(mpl.cm.ScalarMappable(norm=errorNorm, cmap=ErrorCmap), cax=clb_ax2, orientation='vertical', format=formatter)
        cb1.ax.tick_params(labelsize=12) #设置colorbar刻度字体大小。
        cb2.ax.tick_params(labelsize=12) #设置colorbar刻度字体大小。
        for idax, ax in enumerate(axs):
            ax.set_xlim(xlim)
            ax.set_ylim(ylim)
            ax.tick_params(axis='both', which='major', labelsize=12)
            if idax%3!=0:
                ax.set_yticks([])
            if idax/3 < configNum-1:
                ax.set_xticks([])
            if idax%3==0:
                ax.set_ylabel(r'宽度$/\mathrm{m}$', fontdict={'family' : 'Noto Serif CJK SC','color': 'black','weight': 'normal','size': 14,})
                ax.tick_params(axis='y', which='both', left=True, right=False, labelleft=True, labelright=False)
                mySetAxLabelFontFamily(ax, 'Times New Roman')
            if idax/3>=configNum-1:
                ax.set_xlabel(r'长度$/\mathrm{m}$', fontdict={'family' : 'Noto Serif CJK SC','color': 'black','weight': 'normal','size': 14,})
                ax.tick_params(axis='x', which='both', bottom=True, top=False, labelbottom=True, labeltop=False)
                mySetAxLabelFontFamily(ax, 'Times New Roman')
            ax.annotate(axsNames[idax], xy=(-23, 5), xytext=(-23, 5), xycoords='data', color='black', fontsize=16,)

        for i in range(configNum):
            
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                axs[i*3+0].contourf(xCoord, yCoord, obs[i],levels=coutourLevel, cmap=cmap, norm=norm)
                axs[i*3+1].contourf(xCoord, yCoord, recons[i],levels=coutourLevel,  cmap=cmap, norm=norm)
                axs[i*3+2].contourf(xCoord, yCoord, obs[i]-recons[i],levels=coutourLevel, cmap=ErrorCmap, norm=errorNorm)
                axs[i*3+0].annotate(configNames[i], xy=(10, 5), xytext=(10, 5), xycoords='data', color='black', fontsize=12,)
                axs[i*3+1].annotate(configNames[i], xy=(10, 5), xytext=(10, 5), xycoords='data', color='black', fontsize=12,)
                axs[i*3+2].annotate(configNames[i], xy=(10, 5), xytext=(10, 5), xycoords='data', color='black', fontsize=12,)

    cb1.ax.set_title(r'$\mathrm{IP}/\mathrm{ppm}$', fontdict={'family' : 'Times New Roman','color': 'black','weight': 'normal','size': 14,}, loc ='left', pad=10) #侧面'Noto Serif CJK SC'
    # cb2.ax.set_title(r'绝对误差$/\mathrm{PPM}$', fontdict={'family' : 'Noto Serif CJK SC','color': 'black','weight': 'normal','size': 14,}, loc ='left', pad=10) #顶部
    cb2.set_label(r'绝对误差$/\mathrm{ppm}$', fontdict={'family' : 'Noto Serif CJK SC','color': 'black','weight': 'normal','size': 14,},)
    axs[0].set_title(r'观测数据', fontdict={'family' : 'Noto Serif CJK SC','color': 'black','weight': 'normal','size': 14,}, loc ='center', pad=10) #侧面
    axs[1].set_title(r'重建数据', fontdict={'family' : 'Noto Serif CJK SC','color': 'black','weight': 'normal','size': 14,}, loc ='center', pad=10) #侧面
    axs[2].set_title(r'绝对误差', fontdict={'family' : 'Noto Serif CJK SC','color': 'black','weight': 'normal','size': 14,}, loc ='center', pad=10) #侧面
    for ax in axs:
        ax.minorticks_off()
    cb1.minorticks_off()
    cb2.minorticks_off()
    plt.savefig(filename, dpi=dpi, bbox_inches='tight')
    plt.close()
if __name__ == '__main__':
    pass