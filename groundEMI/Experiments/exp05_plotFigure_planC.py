import numpy as np
import sys, os
import time
import matplotlib as mpl
import matplotlib.cm as cm
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
sys.path.append(".")
import myColor as diyColor
import numpy as np
import pickle
plt.rc('font', family='Times New Roman')
import scienceplots # 科研绘图风格包
import matplotlib.collections as mcol
from matplotlib.legend_handler import HandlerLineCollection, HandlerTuple
from matplotlib.lines import Line2D
import matplotlib.ticker as ticker
from mplfonts import use_font

plt.rc('font', family='Times New Roman')
use_font('Noto Serif CJK SC')
plt.rcParams['axes.unicode_minus'] = False
mpl.rcParams['mathtext.fontset'] = 'cm'  # 使用 Computer Modern 字体集
mpl.rcParams['mathtext.rm'] = 'Times New Roman'  # 正常字体
mpl.rcParams['mathtext.it'] = 'Times New Roman:italic'  # 斜体
mpl.rcParams['mathtext.bf'] = 'Times New Roman:bold'  # 粗体
mpl.rcParams['mathtext.sf'] = 'Times New Roman'  # 数学符号

def mySetAxLabelFontFamily(ax, fontFamily='Times New Roman'):
    x1_label = ax.get_xticklabels() 
    [x1_label_temp.set_fontname(fontFamily) for x1_label_temp in x1_label]
    y1_label = ax.get_yticklabels() 
    [y1_label_temp.set_fontname(fontFamily) for y1_label_temp in y1_label]

def onlyPlotData_no_legend(fig, ax1, ax2, xCoord, OPemi, OPIempymod, channelName, colorList4, figName):
    lp_list=[]
    sp_list=[]
    ep_list=[]
    noise = 20
    markers=['$\circ$', '$\circ$ ', '$\circ$', ' $\circ$']
    for idc in range( np.size(OPemi,1)):
        lp,= ax1.plot(xCoord, OPemi[:,idc], color=colorList4[idc], lw='1.5')
        sp=ax1.scatter(xCoord, OPIempymod[:,idc], marker=markers[idc], s=10, color=colorList4[idc])
        error= np.abs(OPemi[:,idc]-OPIempymod[:,idc])
        relaError = np.log(error/noise)
        ep=ax2.scatter(xCoord, error, marker='s', s=10, color=colorList4[idc])
        lp_list.append(lp)
        sp_list.append(sp)
        ep_list.append(ep)
    plotLabs = lp_list+[ tuple(sp_list), tuple(ep_list)]
    legendnames = channelName+ ['解析解', '绝对误差']
    ax1.legend(plotLabs,legendnames, scatterpoints=1, numpoints=1, handler_map={tuple: HandlerTuple(ndivide=None)},  loc='upper right', bbox_to_anchor=(1.45, 1.0), fontsize=12, frameon=False)
    # 显示副刻度线
    for ax in [ax1, ax2]:
        ax.minorticks_off() #关闭
        ax.tick_params(axis="both", which="major", direction="in", width=1, length=3)
        # ax.tick_params(axis="both", which="minor", direction="in", width=0.5, length=2)
        # ax.xaxis.set_minor_locator(ticker.AutoMinorLocator(n=5))
        # ax.yaxis.set_minor_locator(ticker.AutoMinorLocator(n=5))
        mySetAxLabelFontFamily(ax, fontFamily='Times New Roman')
        ax.tick_params(axis='both', which='both', top=True, right=True, labelsize=9,)
        # ax.set_xticks([]) #不要刻度
        ax.xaxis.set_ticklabels([])#不要刻度标签
        
    ax1.set_ylabel(r'实部响应($\mathrm{IP}$)/$\mathrm{ppm}$',fontsize=12,)
    ax1.set_ylim([-400  , 700])
    ax2.set_ylabel(r'绝对误差$/\mathrm{ppm}$', color='k',fontsize=12, labelpad = 15.)
    # ax2.tick_params(axis='y', labelsize=10, colors='k')
    ax2.set_ylim([-1,6])
    # ax2.set_ylim([-7, 0])
    ax1.annotate(r"(a)", (0.3, 550), color='k',size=14,fontfamily = 'Times New Roman')
    ax2.annotate(r"(b)", (0.3, 5), color='k',size=14,fontfamily = 'Times New Roman')

def plotRecMod(fig, ax1, figName, abLayerTop, thickVals, LayerColors):
    yTop = -5
    yBot = 10
    #填充各层
    ax1.set_xlabel(r"月壤厚度$/\mathrm{m}$", fontsize=12)
    ax1.set_ylabel(r'深度$/\mathrm{m}$', fontsize=12, labelpad = 7.)
    ax1.annotate(figName, (0.3, -1.5), color='k',size=14,fontfamily = 'Times New Roman')
    ax1.tick_params(axis='both', which='both', top=True, right=True, labelsize=9,)
    mySetAxLabelFontFamily(ax1, fontFamily='Times New Roman')
    # ax1.text(thickVals[int(np.size(thickVals)/6)], -0.8, 'EMI设备', color='k')
    with plt.style.context(['science',  'no-latex']):
        ax1.fill_between(thickVals, yTop, y2= abLayerTop, color='w')#6495ED
        ax1.fill_between(thickVals, y1=abLayerTop+thickVals*0, y2= abLayerTop+thickVals, color=LayerColors[1])
        ax1.fill_between(thickVals, y1=abLayerTop+thickVals, y2= yBot, color=LayerColors[2])

        #测线
        ax1.plot(thickVals, thickVals*0, '--', linewidth = 1, label ='measuring line', color='k')
        #上层
        ax1.text(3.25, -2.0, fr'$\chi$ = {0} SI',c='k')
        #红色
        ax1.text(3.25, 2.8, fr'$\chi$ = {1e-3} SI',c='k')
        #下层
        ax1.text(3.25, 8.0, fr'$\chi$ = {0} SI',c='k')

        ax1.set_xlim([np.min(thickVals),np.max(thickVals)])
        ax1.set_ylim([yTop-0.4,yBot])
        ax1.invert_yaxis()

def smallMod(fig, ax1,figName, yRange, depth, LayerColors):
    ax1.annotate('真空', (.75, -1.), c='k',fontsize=12)
    ax1.annotate('月壤', (.75, depth[0]+2.), c='k',fontsize=12)
    ax1.annotate('基岩', (.75, depth[1]+1.5), c='k',fontsize=12)
    ax1.set_ylabel(r'深度$/\mathrm{m}$', fontsize=12)
    ax1.annotate(figName, (0.1, -3.5), color='k',size=14,fontfamily = 'Times New Roman')
    with plt.style.context(['science',  'no-latex']):
        xRange = [0, 3]
        xCoord = np.linspace(xRange[0], xRange[1], 15)
        #上界面
        yTop = np.random.random(np.size(xCoord))*0.2+yRange[1]-0.2
        yTop[0]=yTop[-1]= yRange[1]
        #下界面
        yBot = np.random.random(np.size(xCoord))*0.2+yRange[0]
        yBot[0]=yBot[-1]= yRange[0]
        #绘制上下界面
        ax1.plot(xCoord, yTop,'k-',)
        ax1.plot(xCoord, yBot,'k-',)
        #绘制两个线圈
        def plotCircle(x0,y0,a,b):
            s = np.linspace(0,np.pi*2,51)
            y = y0+b*np.sin(s)
            x = x0+a*np.cos(s)
            return x,y
        tx,ty = plotCircle(0.5, 0, 0.3, 0.11)
        rx,ry = plotCircle(2.5, 0, 0.3, 0.11)
        # ax1.plot(tx,ty,'w-',)#绘制两个线圈
        # ax1.plot(rx,ry,'w-',)#绘制两个线圈
        #设置显示范围
        ax1.set_xlim(xRange)
        ax1.set_ylim(yRange)
        #填充
        ax1.fill_between(xCoord, y1=yBot, y2=depth[0], color='none')
        for idx in range(np.size(depth)-1):
            ax1.fill_between(xCoord, y1=depth[idx], y2=depth[idx+1], color=LayerColors[idx+1])
        ax1.fill_between(xCoord, y1=depth[-1], y2=yTop, color=LayerColors[-1])

        
        #文本起始位置
        # ax1.annotate('', xy=(0.4, 0.), xytext=(2.6, 0.), arrowprops=dict(arrowstyle="<->", color='w'))
        # ax1.text(1.1, -0.1,'2.0 m', fontdict={'size':10,'color':'w'}) #文本起始位置
        # ax1.annotate('Tx', (0.3, -0.2), c='w')
        # ax1.annotate('Rx', (2.3, -0.2), c='w')
        # ax1.annotate(figName, (0.1, -1.5), color='w',size=14,)
        # #层参数标注
        # ax1.annotate(r'$\sigma_a$', (1, depth[0]+0.5), color='w',size=12,)
        # ax1.annotate(r'$\chi_a$=$\chi_0$', (1, depth[0]+1.5), color='w',size=12,)

        # # #背景参数标注
        # ax1.annotate(r'$\sigma_0$', (1, -1.2), color='w',size=12,)
        # ax1.annotate(r'$\chi_0$', (2, -1.2), color='w',size=12,)
        # ax1.annotate(r'Reference model', (0.,-2.5), color='k',size=12,)
        # ax1.annotate(r'$\sigma_0$', (1,2), color='w',size=12,)
        # ax1.annotate(r'$\chi_0$', (2,2), color='w',size=12,)
        # ax1.annotate(r'$\sigma_0$', (1.5, 1.5), color='w',size=12,)
        ax1.yaxis.tick_right()
        ax1.yaxis.set_label_position("right")
        ax1.invert_yaxis()
        ax1.set_xticks([])#移除刻度线(数值)
        ax1.spines['right'].set_visible(True)
        ax1.spines['top'].set_visible(False)
        ax1.spines['bottom'].set_visible(False)
        ax1.tick_params(bottom=False,top=False,left=False,right=True)#移除刻度线(小尖尖)
        mySetAxLabelFontFamily(ax1, fontFamily='Times New Roman')
        ax1.tick_params(axis='both', which='both', top=True, right=True, labelsize=9,)
if __name__== "__main__":
    outDir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'validity')
    onlyPlot = True
    if not os.path.exists(outDir):
        os.makedirs(outDir)
    saveFigFile = os.path.join(outDir, 'validity_fig_planC.jpg')
    saveDataFile = os.path.join(outDir, 'validity_data.pkl')
    saveDataFile2 = os.path.join(outDir, 'validity_data_3And6.pkl')
    lunar_air_rho_day = 1e6
    lunar_air_rho_night = 1e12
    lunar_soil_rho = 1e4
    lunar_base_rho = 1e5

    lunar_air_chi = 0.0
    lunar_soil_chi = 1e-4
    lunar_base_chi = 0.0

    lunar_air_mu =1.0+lunar_air_chi
    lunar_soil_mu =1.0+lunar_soil_chi
    lunar_base_mu =1.0+lunar_base_chi

    ySize = xSize = 101
    zSize = 100
    xCoord = np.linspace(-20, 20, xSize)
    yCoord = xCoord.copy()
    zCoord = np.linspace(0.0, 20, (zSize+1))
    channelSize = 4
    sHeight = np.array([-0.2, -0.2, -0.2, -0.2,])
    offsetX = np.array([1.0, 1.1, 2.0, 2.1])
    offsetY = np.zeros(np.shape(offsetX))
    configration = np.array([0, 1, 0, 1],dtype=np.uint64)
    [xCoord, yCoord, zCoord, sHeight, configration, offsetX, offsetY, thickness_soil, saveObsPPM, lunar_T, lunar_I, lunar_M, lunar_C] = pickle.load(open(saveDataFile, 'rb'))
    idEnd = np.where(thickness_soil>=8.0)[0][1]

    [_, _, _, _, configration2, offsetX2, _, _, saveObsPPM2, _, _, lunar_M2, _ ] = pickle.load(open(saveDataFile2, 'rb'))

    xCoord = thickness_soil[:idEnd]
    OPemi = saveObsPPM[:idEnd,:]
    OPIempymod = lunar_M[:idEnd,:]
    OPemi2 = saveObsPPM2[:idEnd,:]
    OPIempymod2 = lunar_M2[:idEnd,:]

    configration = np.concatenate((configration, configration2))
    offset = np.concatenate((offsetX, offsetX2))
    print(f"offset:{offset}")
    names = []
    for i in range(np.size(configration)):
        if configration[i] == 0:
            names.append("HCP"+str(offset[i]))
        else:
            names.append("PERPx"+str(offset[i]))
    
    OPemi = np.hstack((OPemi, OPemi2))
    OPIempymod = np.hstack((OPIempymod, OPIempymod2))
    plot_channel = [4,5,6,7] # 选择绘制那些通道
    OPemi = OPemi[:,plot_channel]
    OPIempymod = OPIempymod[:,plot_channel]
    names = np.array(names)[plot_channel].tolist()
    print(f"names:{names}")
    print(f"offset:{np.shape(offset)} OPemi: {np.shape(OPemi)}, lunar_M: {np.shape(OPIempymod)}")
    
    # for idd in range(np.size(xCoord)):
    #     print(f"thickness:{thickness_soil[idd]:.2f}, offset:{offsetX[2]:.2f},  lin:{OPemi[idd,2]:.4f}, ana:{OPIempymod[idd,2]:.4f}")

    channelName = names
    channelName = [r'$\mathrm{HCP}3.0$', r'$\mathrm{PERPx}3.1$', r'$\mathrm{HCP}6.0$', r'$\mathrm{PERPx}6.1$']
    colorList4 = ['#E84445','#1999B2','#F39DA0', '#7DCE9B']

    plt.figure()
    ax1_ax2_xlim = [xCoord[0], xCoord[-1]]
    fig = plt.figure(figsize=(6,5), dpi=600)
    ax1 = plt.subplot2grid((8, 8), (0, 0), colspan=6, rowspan=3)
    ax2 = plt.subplot2grid((8, 8), (3, 0), colspan=6, rowspan=3)
    ax3 = plt.subplot2grid((4, 4), (3, 0), colspan=3, rowspan=1)
    
    # ax_lab = plt.subplot2grid((4, 4), (0, 3), colspan=1, rowspan=1)

    ax1.set_xlim(ax1_ax2_xlim)
    ax2.set_xlim(ax1_ax2_xlim)
    ax3.set_xlim(ax1_ax2_xlim)
    onlyPlotData_no_legend(fig, ax1, ax2, xCoord, OPemi, OPIempymod, channelName, colorList4, figName='(a)')

    #绘制模型集合
    depth = [ 0.3, 4.3]
    thickVals = xCoord
    LayerColors0=[diyColor.colorGroup1[0].hex,
                            diyColor.colorGroup1[-3].hex,
                            diyColor.colorGroup1[0].hex]
    LayerColors=[diyColor.Mycolor(240,255, 255).hex,
                diyColor.Mycolor(220, 220, 220).hex,
                 diyColor.Mycolor(180, 180, 180).hex]
    plotRecMod(fig, ax3, figName='(c)', abLayerTop=0.15, thickVals=thickVals,
                        LayerColors=LayerColors)


    #绘制单个模型样本
    addFigure_D = False
    if addFigure_D:
        ax4 = plt.subplot2grid((8, 8), (4, 7), colspan=1, rowspan=4)
        retangleX = np.array([7, 7.3, 7.3, 7, 7])+0.7
        retangleY = [-5+0.2, -5+0.2, 10-0.2,10-0.2, -5+0.5]
        with plt.style.context(['science',  'no-latex']):
            ax3.plot(retangleX, retangleY,'-', c=diyColor.colorGroup1[3].hex,linewidth = 3,)
        smallMod(fig, ax4, figName='(d)', yRange=[-5 , 10], depth = [ 0.15, 7.15+0.7], 
                LayerColors=LayerColors)

        # 跨图图标
        with plt.style.context(['science',  'no-latex']):
            bbox_args = dict(boxstyle="round", fc="lightgreen")
            arrow_args = dict(arrowstyle="fancy", color='r')
            ax1.annotate('',
                        xy=(1, 10), xycoords=ax4.transData,#跨子图设置
                        xytext=(7.8, 10), textcoords=ax3.transData,
                        bbox=bbox_args,
                        arrowprops=dict(connectionstyle="arc3, rad=0.6",
                                        **arrow_args,
                                        ))

    fig.savefig(saveFigFile, dpi=600, bbox_inches='tight')
    # axLegnd

