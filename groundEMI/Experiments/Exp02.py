# 绘制装置随着地表浅层厚度变化的响应曲线
import numpy as np
import warnings
import sys,os
from tqdm import tqdm #for 进度条
import time
import empymod 
import eval_IPOP_empymod_func as eval_IPOP
warnings.filterwarnings("ignore")
from tkinter import Scale
import matplotlib.cm as cm
import matplotlib as mpl
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import matplotlib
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

def plot_IPOP_depth(depth, IP_T, IP_I, IP_M, IP_C, saveFigureFile, dpi):
    # with plt.style.context(['science',  'no-latex']):
        fig, ax = plt.subplots(1, 1, figsize=(4, 3))
        ax.plot(depth, IP_T, label=r'IP', marker='o', lw=.5, markersize=5, c='C0', markerfacecolor='none')
        ax.plot(depth, IP_I, label=r'IP$_I$', marker='^', lw=.5, markersize=5, c='C1', markerfacecolor='none')
        ax.plot(depth, IP_M, label=r'IP$_M$', marker='s', lw=.5, markersize=5, c='C2', markerfacecolor='none')
        ax.plot(depth, IP_C, label=r'IP$_C$', marker='p', lw=.5, markersize=5, c='C3', markerfacecolor='none')
        ax.legend(frameon=False, ncol=1,  fontsize=8.5)
        ax.set_xlabel('Depth (m)')
        ax.set_ylabel('IP')
        ax.set_title('IPOP response with depth')
        fig.savefig(saveFigureFile, dpi=dpi, bbox_inches='tight')

def plotLunarAndEarth_HCP2(depth_soil, lunar_T, lunar_I, lunar_M, lunar_C, earth_T, earth_I, earth_M, earth_C, saveObsFigureFile_onlyname, dpi):
    # with plt.style.context(['science','high-contrast',  'no-latex',]):
        colors = ['#1E90FF', '#FF69B4', '#00FA9A', '#FF8C00']
        fig, ax = plt.subplots(1, 1, figsize=(4, 3))
        ax.plot(depth_soil, earth_T, label=r'$\mathrm{IP}^{\mathrm{earth}}$', lw=1,  c='k',)
        ax.scatter(depth_soil, earth_M, label=r'$\mathrm{IP}_\mathrm{M}^{\mathrm{earth}}$',  marker='o', s=10, c='k', edgecolors='none')
        ax.plot(depth_soil, lunar_T, label=r'$\mathrm{IP}^{\mathrm{lunar}}$', lw=1, ls='--', color='k',  markerfacecolor='none')
        ax.scatter(depth_soil,lunar_M, label=r'$\mathrm{IP}_\mathrm{M}^{\mathrm{lunar}}$', marker='s', s=25, c='none', edgecolors='k')

        id_LineV = np.where(np.abs(lunar_T-lunar_T[-1])>0.1*np.abs(lunar_T[-1]))[0][-1]
        # ax.plot([depth_soil[0], depth_soil[-1]], [lunar_T[-1], lunar_T[-1]], ls='--', lw=1, c=colors[0])
        # ax.plot([depth_soil[id_LineV], depth_soil[id_LineV]], [0, lunar_T[id_LineV]], ls='--', lw=1, c=colors[1])
        # ax.annotate(r'10% 差异', xy=(depth_soil[id_LineV]+0.1, 350), xycoords='data', fontsize=10, color=colors[1])    
        if (depth_soil[id_LineV] >5.):
            ax.annotate(r'(b)', xy=(0.5,700), xycoords='data', fontsize=12, color='k',fontfamily = 'Times New Roman')
        else:
            ax.annotate(r'(a)', xy=(0.5,700), xycoords='data', fontsize=12, color='k',fontfamily = 'Times New Roman')


        ax.legend(frameon=False, ncol=1,  fontsize=8.5, loc=4)
        ax.set_xlabel(r'土壤厚度$/\mathrm{m}$')
        # 显示副刻度线
        
        ax.tick_params(axis='both', which='both', top=True, right=True)
        ax.tick_params(axis="both", which="major", direction="in", width=1, length=3)
        mySetAxLabelFontFamily(ax, fontFamily='Times New Roman')
        # ax.tick_params(axis="both", which="minor", direction="in", width=0.5, length=2)
        # ax.xaxis.set_minor_locator(ticker.AutoMinorLocator(n=5))
        # ax.yaxis.set_minor_locator(ticker.AutoMinorLocator(n=5))
        ax.minorticks_off()
        formatter = mpl.ticker.FuncFormatter(custom_thousand_sep)
        ax.yaxis.set_major_formatter(formatter)
        # ax.set_title('IP difference between lunar and earth')
        ax.set_ylabel(r'$\mathrm{IP}/\mathrm{PPM}$')
        ax.set_xlim(0.1, 10)
        ax.set_ylim(0, 800)
        fig.savefig(saveObsFigureFile_onlyname, dpi=dpi, bbox_inches='tight')


def plotLunarAndEarth_HCP2_OP_LowMS(depth_soil, lunar_T, lunar_I, lunar_M, lunar_C, earth_T, earth_I, earth_M, earth_C, saveObsFigureFile_onlyname, dpi):
    colors = ['#1E90FF', '#FF69B4', '#00FA9A', '#FF8C00']
    fig, ax = plt.subplots(1, 1, figsize=(4, 3))
    ax.plot(depth_soil, earth_T, label=r'$\mathrm{OP}^{\mathrm{earth}}$', lw=1,  c='k',)
    ax.scatter(depth_soil, earth_I, label=r'$\mathrm{OP}_\mathrm{I}^{\mathrm{earth}}$', marker='o', s=20, c='k', edgecolors='none')
    ax.tick_params(axis="both", which="major", direction="in", width=1, length=3)
    formatter = mpl.ticker.FuncFormatter(custom_thousand_sep)
    ax.yaxis.set_major_formatter(formatter)
    mySetAxLabelFontFamily(ax, fontFamily='Times New Roman')
    ax2 = ax.twinx()
    ax2.plot(depth_soil, lunar_T, label=r'$\mathrm{OP}^{\mathrm{lunar}}$', lw=1, ls='-', color=colors[1])
    ax2.scatter(depth_soil, lunar_I, label=r'$\mathrm{OP}_\mathrm{I}^{\mathrm{lunar}}$', marker='o', s=20, c=colors[1], edgecolors='none')
    mySetAxLabelFontFamily(ax2, fontFamily='Times New Roman')
    ax2.set_ylim(0, 2)
    ax.annotate(r'(a)', xy=(0.5, 1360), xycoords='data', fontsize=12, color='k',fontfamily = 'Times New Roman')
    ax2.spines['right'].set_color(colors[1])

    ax2.tick_params(axis='y', labelsize=12, colors=colors[1])
    ax.set_ylabel(r'$\mathrm{OP}$(地)$/\mathrm{PPM}$', color='k')
    ax2.set_ylabel(r'$\mathrm{OP}$(月)$/\mathrm{PPM}$', color=colors[1])
    ax2.tick_params(axis="both", which="major", direction="in", width=1, length=3)

    ax.tick_params(axis='both', which='both', top=True)
    ax.set_ylim(0, 1500)
    ax.set_xlim(0.1, 10)
    
    ax.legend(frameon=False, ncol=2, fontsize=8.5, loc ='lower center',bbox_to_anchor=(0.5, 0.1) )
    ax2.legend(frameon=False, ncol=2, fontsize=8.5, loc ='lower center',bbox_to_anchor=(0.5, 0.01)   )
    # ax.set_title('OP response with low MS')
    ax.set_xlabel(r'土壤厚度$/\mathrm{m}$')
    # ax.set_ylabel('OP PPM')
    fig.savefig(saveObsFigureFile_onlyname, dpi=dpi, bbox_inches='tight')

def plotLunarAndEarth_HCP2_OP_highMS(depth_soil, lunar_T, lunar_I, lunar_M, lunar_C, earth_T, earth_I, earth_M, earth_C, saveObsFigureFile_onlyname, dpi):
    colors = ['#1E90FF', '#FF69B4', '#00FA9A', '#FF8C00']
    with plt.style.context(['science','high-contrast',  'no-latex']):
        fig, ax = plt.subplots(1, 1, figsize=(4, 3))
        ax.plot(depth_soil, earth_T, label=r'OP$_T^{earth}$', marker='o', lw=1, markersize=3, c='k',)
        ax.plot(depth_soil, earth_I, label=r'OP$_I^{earth}$', marker='s', lw=1, markersize=5, c='k',markerfacecolor='none')
        ax.fill_between(depth_soil, earth_I, earth_I+earth_M, alpha=0.2, facecolor='b')
        ax.fill_between(depth_soil, earth_I + earth_M, earth_T, alpha=0.2, facecolor='g')
        ax.legend(frameon=False, ncol=1, loc='upper left', fontsize=8.5)
        ax.set_xlim(0.1, 10)
        ax.set_title('OP response with high MS')
        ax.set_xlabel('Thichness of soil (m)')
        ax.set_ylabel('OP on the earth PPM ')
        ax.annotate('coupling effects', xy=(6, 550), xytext=(5.5, 450),
                     xycoords='data', fontsize=10, color='g',
                     arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=.5'))
        ax.annotate('coupling effects', xy=(5.5, 350), xytext=(5.5, 450),
                     xycoords='data', fontsize=10, color='g',
                     arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=.5'))
        ax2 = ax.twinx()
        colorAx2 = colors[1]
        ax2.spines['right'].set_color(colorAx2)
        ax2.tick_params(axis='y', labelsize=12, colors=colorAx2)
        ax2.plot(depth_soil, lunar_T, label=r'OP$_T^{lunar}$', marker='o', lw=1, ls='--', markersize=4, color=colorAx2,  markerfacecolor='none')
        ax2.plot(depth_soil, lunar_I, label=r'OP$_I^{lunar}$', marker='s', lw=1, ls='--', markersize=6, color=colorAx2,  markerfacecolor='none')
        ax2.fill_between(depth_soil, lunar_I, lunar_I+lunar_M, alpha=0.2, facecolor='b')
        ax2.fill_between(depth_soil, lunar_I+lunar_M, lunar_T, alpha=0.2, facecolor='g')
        ax2.legend(frameon=False, ncol=1, loc='lower right', fontsize=8.5, facecolor=colorAx2, edgecolor=colorAx2)
        ax2.set_ylim(0, 1)
        ax2.set_ylabel('OP on the moon PPM', color=colorAx2)
        def custom_thousand_sep(x, pos):
            return f"{x:,.0f}".replace(',', ' ')# 使用逗号格式化后替换为空格
        formatter = mpl.ticker.FuncFormatter(custom_thousand_sep)
        ax.yaxis.set_major_formatter(formatter)
        #渐进线
        # ax.plot([depth_soil[0], depth_soil[-1]], [earth_T[-1], earth_T[-1]], ls='--', lw=0.3, c='k')
        # id_LineV = np.where(np.abs(earth_T-earth_T[-1])>0.1*np.abs(earth_T[-1]))[0][-1]
        # ax.plot([depth_soil[id_LineV], depth_soil[id_LineV]], [0, earth_T[-1]], ls='--', lw=0.3, c='k')
        # ax2.plot([depth_soil[0], depth_soil[-1]], [lunar_T[-1], lunar_T[-1]], ls='--', lw=0.3, c=colors[1])
        # id_LineV = np.where(np.abs(lunar_T-lunar_T[-1])>0.1*np.abs(lunar_T[-1]))[0][-1]
        # ax2.plot([depth_soil[id_LineV], depth_soil[id_LineV]], [0, lunar_T[-1]], ls='--', lw=0.3, c=colors[1])
        # ax2.set_ylim(0, 1)
        # ax2.annotate('10% difference', xy=(3.5, 0.3), xycoords='data', fontsize=10, color='k')
        ax.set_ylim(0, 700)
        fig.savefig(saveObsFigureFile_onlyname, dpi=dpi, bbox_inches='tight')

def plotLunarAndEarth_HCP6_OP_LowMS(depth_soil, lunar_T, lunar_I, lunar_M, lunar_C, earth_T, earth_I, earth_M, earth_C, saveObsFigureFile_onlyname, dpi):
    colors = ['#1E90FF', '#FF69B4', '#00FA9A', '#FF8C00']
    # with plt.style.context(['science','high-contrast',  'no-latex']):
    fig, ax = plt.subplots(1, 1, figsize=(4, 3))
    ax.plot(depth_soil, earth_T, label=r'$\mathrm{OP}^{\mathrm{earth}}$', lw=1,  c='k',)
    ax.scatter(depth_soil, earth_I, label=r'$\mathrm{OP}_\mathrm{I}^{\mathrm{earth}}$', marker='o', s=20, c='k', edgecolors='none')
    
    ax.tick_params(axis="both", which="major", direction="in", width=1, length=3)
    # ax.tick_params(axis="both", which="minor", direction="in", width=0.5, length=2)
    # ax.xaxis.set_minor_locator(ticker.AutoMinorLocator(n=5))
    # ax.yaxis.set_minor_locator(ticker.AutoMinorLocator(n=5))
    # ax.minorticks_off()
    formatter = mpl.ticker.FuncFormatter(custom_thousand_sep)
    ax.yaxis.set_major_formatter(formatter)
    
    ax2 = ax.twinx()
    ax2.plot(depth_soil, lunar_T, label=r'$\mathrm{OP}^{\mathrm{lunar}}$', lw=1, ls='-', color=colors[1])
    ax2.scatter(depth_soil, lunar_I, label=r'$\mathrm{OP}_\mathrm{I}^{\mathrm{lunar}}$', marker='o', s=20, c=colors[1], edgecolors='none')
    mySetAxLabelFontFamily(ax, fontFamily='Times New Roman')
    mySetAxLabelFontFamily(ax2, fontFamily='Times New Roman')
    ax2.spines['right'].set_color(colors[1])

    ax2.tick_params(axis='y', labelsize=12, colors=colors[1])
    ax.set_ylabel(r'$\mathrm{OP}$(地)$/\mathrm{PPM}$', color='k')
    ax2.set_ylabel(r'$\mathrm{OP}$(月)$/\mathrm{PPM}$', color=colors[1])
    
    ax2.tick_params(axis="both", which="major", direction="in", width=1, length=3)
    # ax2.tick_params(axis="both", which="minor", direction="in", width=0.5, length=2, colors=colors[1])
    # ax2.xaxis.set_minor_locator(ticker.AutoMinorLocator(n=5))
    # ax2.yaxis.set_minor_locator(ticker.AutoMinorLocator(n=5))
    # ax2.minorticks_off()
    ax.tick_params(axis='both', which='both', top=True)

    ax.legend(frameon=False,ncol=2,fontsize=8.5,loc ='upper right',bbox_to_anchor=(.99, .99) )
    ax2.legend(frameon=False,ncol=2,fontsize=8.5,loc ='upper right',bbox_to_anchor=(.99, .90))
    ax.set_xlabel(r'土壤厚度$/\mathrm{m}$')
    ax.annotate('(b)', xy=(1, 6200), xycoords='data', fontsize=12, color='k')
    ax.set_xlim(0.1, 20)
    ax.set_ylim(0, 7000)
    ax2.set_ylim(0, 10)
    fig.savefig(saveObsFigureFile_onlyname, dpi=dpi, bbox_inches='tight')


if __name__ == '__main__':
    outDataPrefix = "moonExp02_"
    FILEPATH = os.path.dirname(os.path.abspath(__file__))
    outDir = os.path.join(FILEPATH, 'Exp02_Results')
    if not os.path.exists(outDir):
        os.makedirs(outDir)
    saveFigureFile = os.path.join(outDir, outDataPrefix+'IPOP.jpg')
    saveObsFigureFile_onlyname = os.path.join(outDir, outDataPrefix)

    moon_Air_rho_day = 1e12
    moon_Air_rho_night = 1e6
    moon_soil = {
        'rho_day_range': [1e8, 1e12],
        'rho_night_range': [1e6, 1e8],
        'chi_day_range': [1e-4, 1e-3],
        'chi_night_range': [1e-4, 1e-3],
    }
    moon_base ={
        'rho_day_range': 1e5,
        'rho_night_range': 1e5,
        'chi_day_range': 0,
        'chi_night_range': 0,
    }

    depth_soil_0 = np.linspace(0.1, 4, 14)
    depth_soil_1 = np.linspace(4, 15+11, 27+11)
    depth_soil = np.concatenate((depth_soil_0, depth_soil_1[1:]))

    lunar_T = np.zeros(len(depth_soil))
    lunar_I = np.zeros(len(depth_soil))
    lunar_M = np.zeros(len(depth_soil))
    lunar_C = np.zeros(len(depth_soil))

    earth_T =np.zeros(len(depth_soil))
    earth_I =np.zeros(len(depth_soil))
    earth_M =np.zeros(len(depth_soil))
    earth_C =np.zeros(len(depth_soil))

    for idDepth in range(len(depth_soil)):
        thichkness = depth_soil[idDepth]
        rho_Air = moon_Air_rho_day
        mu_air = mu_base = 1.0
        mu_soil = 1.0 + 1e-3
        rho_soil_lunar = 1e4
        rho_base_lunar = 1e5
        (lunar_T[idDepth], lunar_I[idDepth], lunar_M[idDepth], lunar_C[idDepth])=eval_IPOP.evaluateIP2(
                                            depth=np.array([0., thichkness]), 
                                            elecRhos=np.array([rho_Air, rho_soil_lunar, rho_base_lunar]),
                                            bg_elecRhos=np.array([rho_Air, rho_base_lunar, rho_base_lunar]), 
                                            magMu=np.array([mu_air, mu_soil, mu_base]),
                                            bg_magMu=np.array([mu_air, mu_base, mu_base]),
                                            freq=9000, 
                                            src=np.array([0, 0, -0.2, 0, 90]),
                                            rec=np.array([6, 0, -0.2, 0, 90]) )
        rho_soil_earth = 1e2
        rho_base_earth = 1e3
        (earth_T[idDepth], earth_I[idDepth], earth_M[idDepth], earth_C[idDepth])=eval_IPOP.evaluateIP2(
                                            depth=np.array([0., thichkness]), 
                                            elecRhos=np.array([rho_Air, rho_soil_earth, rho_base_earth]),
                                            bg_elecRhos=np.array([rho_Air, rho_base_earth, rho_base_earth]),
                                            magMu=np.array([mu_air, mu_soil, mu_base]),
                                            bg_magMu=np.array([mu_air, mu_base, mu_base]),
                                            freq=9000, 
                                            src=np.array([0, 0, -0.2, 0, 90]),
                                            rec=np.array([6, 0, -0.2, 0, 90]))
    plotLunarAndEarth_HCP2(depth_soil, lunar_T, lunar_I, lunar_M, lunar_C, earth_T, earth_I, earth_M, earth_C, saveObsFigureFile_onlyname+'lunar_erarth_IP_HCP6.jpg', dpi=600)


    depth_soil_0 = np.linspace(0.1, 4, 14)
    depth_soil_1 = np.linspace(4, 26, 27*2-1)
    depth_soil = np.concatenate((depth_soil_0, depth_soil_1[1:]))

    lunar_T = np.zeros(len(depth_soil))
    lunar_I = np.zeros(len(depth_soil))
    lunar_M = np.zeros(len(depth_soil))
    lunar_C = np.zeros(len(depth_soil))

    earth_T =np.zeros(len(depth_soil))
    earth_I =np.zeros(len(depth_soil))
    earth_M =np.zeros(len(depth_soil))
    earth_C =np.zeros(len(depth_soil))

    #figure 2 OP 低磁化
    for idDepth in range(len(depth_soil)):
        thichkness = depth_soil[idDepth]
        rho_Air = moon_Air_rho_day
        mu_air = mu_base = 1.0
        mu_soil = 1.0 + 1e-4
        rho_soil_lunar = 1e5
        rho_base_lunar = 1e6
        (lunar_T[idDepth], lunar_I[idDepth], lunar_M[idDepth], lunar_C[idDepth])=eval_IPOP.evaluateOP2(
                                            depth=np.array([0., thichkness]), 
                                            elecRhos=np.array([rho_Air, rho_soil_lunar, rho_base_lunar]),
                                            bg_elecRhos=np.array([rho_Air, rho_base_lunar, rho_base_lunar]), 
                                            magMu=np.array([mu_air, mu_soil, mu_base]),
                                            bg_magMu=np.array([mu_air, mu_base, mu_base]),
                                            freq=9000, 
                                            src=np.array([0, 0, -0.2, 0, 90]),
                                            rec=np.array([3, 0, -0.2, 0, 90]) )
        rho_soil_earth = 1e2
        rho_base_earth = 1e3
        (earth_T[idDepth], earth_I[idDepth], earth_M[idDepth], earth_C[idDepth])=eval_IPOP.evaluateOP2(
                                            depth=np.array([0., thichkness]), 
                                            elecRhos=np.array([rho_Air, rho_soil_earth, rho_base_earth]),
                                            bg_elecRhos=np.array([rho_Air, rho_base_earth, rho_base_earth]),
                                            magMu=np.array([mu_air, mu_soil, mu_base]),
                                            bg_magMu=np.array([mu_air, mu_base, mu_base]),
                                            freq=9000, 
                                            src=np.array([0, 0, -0.2, 0, 90]),
                                            rec=np.array([3, 0, -0.2, 0, 90]))

    plotLunarAndEarth_HCP2_OP_LowMS(depth_soil, lunar_T, lunar_I, lunar_M, lunar_C, earth_T, earth_I, earth_M, earth_C, saveObsFigureFile_onlyname+'lunar_erarth_OP_HCP3_lowMS.jpg', dpi=600)

    depth_soil_0 = np.linspace(0.1, 8, 14)
    depth_soil_1 = np.linspace(8, 52, 27*2-1)
    depth_soil = np.concatenate((depth_soil_0, depth_soil_1[1:]))
    for idDepth in range(len(depth_soil)):
        thichkness = depth_soil[idDepth]
        rho_Air = moon_Air_rho_day
        mu_air = mu_base = 1.0
        mu_soil = 1.0 + 1e-4
        rho_soil_lunar = 1e5
        rho_base_lunar = 1e6
        (lunar_T[idDepth], lunar_I[idDepth], lunar_M[idDepth], lunar_C[idDepth])=eval_IPOP.evaluateOP2(
                                            depth=np.array([0., thichkness]), 
                                            elecRhos=np.array([rho_Air, rho_soil_lunar, rho_base_lunar]),
                                            bg_elecRhos=np.array([rho_Air, rho_base_lunar, rho_base_lunar]), 
                                            magMu=np.array([mu_air, mu_soil, mu_base]),
                                            bg_magMu=np.array([mu_air, mu_base, mu_base]),
                                            freq=9000, 
                                            src=np.array([0, 0, -0.2, 0, 90]),
                                            rec=np.array([6, 0, -0.2, 0, 90]) )
        rho_soil_earth = 1e2
        rho_base_earth = 1e3
        (earth_T[idDepth], earth_I[idDepth], earth_M[idDepth], earth_C[idDepth])=eval_IPOP.evaluateOP2(
                                            depth=np.array([0., thichkness]), 
                                            elecRhos=np.array([rho_Air, rho_soil_earth, rho_base_earth]),
                                            bg_elecRhos=np.array([rho_Air, rho_base_earth, rho_base_earth]),
                                            magMu=np.array([mu_air, mu_soil, mu_base]),
                                            bg_magMu=np.array([mu_air, mu_base, mu_base]),
                                            freq=9000, 
                                            src=np.array([0, 0, -0.2, 0, 90]),
                                            rec=np.array([6, 0, -0.2, 0, 90]))

    plotLunarAndEarth_HCP6_OP_LowMS(depth_soil, lunar_T, lunar_I, lunar_M, lunar_C, earth_T, earth_I, earth_M, earth_C, saveObsFigureFile_onlyname+'lunar_erarth_OP_HCP6_lowMS.jpg', dpi=600)




    exit()
    #figure 2 OP 高磁化
    for idDepth in range(len(depth_soil)):
        thichkness = depth_soil[idDepth]
        rho_Air = moon_Air_rho_day
        mu_air = mu_base = 1.0
        mu_soil = 1.0 + 0.1
        rho_soil_lunar = 1e5
        rho_base_lunar = 1e6
        (lunar_T[idDepth], lunar_I[idDepth], lunar_M[idDepth], lunar_C[idDepth])=eval_IPOP.evaluateOP2(
                                            depth=np.array([0., thichkness]), 
                                            elecRhos=np.array([rho_Air, rho_soil_lunar, rho_base_lunar]),
                                            bg_elecRhos=np.array([rho_Air, rho_base_lunar, rho_base_lunar]), 
                                            magMu=np.array([mu_air, mu_soil, mu_base]),
                                            bg_magMu=np.array([mu_air, mu_base, mu_base]),
                                            freq=9000, 
                                            src=np.array([0, 0, -0.2, 0, 90]),
                                            rec=np.array([2, 0, -0.2, 0, 90]) )
        rho_soil_earth = 1e2
        rho_base_earth = 1e3
        (earth_T[idDepth], earth_I[idDepth], earth_M[idDepth], earth_C[idDepth])=eval_IPOP.evaluateOP2(
                                            depth=np.array([0., thichkness]), 
                                            elecRhos=np.array([rho_Air, rho_soil_earth, rho_base_earth]),
                                            bg_elecRhos=np.array([rho_Air, rho_base_earth, rho_base_earth]),
                                            magMu=np.array([mu_air, mu_soil, mu_base]),
                                            bg_magMu=np.array([mu_air, mu_base, mu_base]),
                                            freq=9000, 
                                            src=np.array([0, 0, -0.2, 0, 90]),
                                            rec=np.array([2, 0, -0.2, 0, 90]))

    plotLunarAndEarth_HCP2_OP_highMS(depth_soil, lunar_T, lunar_I, lunar_M, lunar_C, earth_T, earth_I, earth_M, earth_C, saveObsFigureFile_onlyname+'lunar_erarth_OP_HCP2_highMS.jpg', dpi=600)