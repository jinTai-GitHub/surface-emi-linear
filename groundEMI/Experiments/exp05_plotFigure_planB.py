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


def onlyPlotData_no_legend(fig, ax1, xCoord, OPemi, OPIempymod, channelName, colorList4, figName):
    with plt.style.context(['science',  'no-latex']):
        axTwin = ax1.twinx()
        ax1.set_xticks([]) #不要刻度
        ax1.set_ylabel('IP (PPM)',fontsize=12,)
        axTwin.set_ylabel(r'$log_{\epsilon}^{error}$', color='b',fontsize=12,)
        axTwin.tick_params(axis='y', labelsize=10, colors='b')
        axTwin.set_ylim([-7, 0])
        lp_list=[]
        sp_list=[]
        ep_list=[]
        noise = 20
        markers=['$\circ$', '$\circ$ ', '$\circ$', ' $\circ$']
        for idc in range( np.size(OPemi,1)):
            lp,= ax1.plot(xCoord, OPemi[:,idc], color=colorList4[idc], lw='1.5')
            sp=ax1.scatter(xCoord, OPIempymod[:,idc], marker=markers[idc], s=6, color=colorList4[idc])
            error= np.abs(OPemi[:,idc]-OPIempymod[:,idc])
            relaError = np.log(error/noise)
            ep=axTwin.scatter(xCoord, relaError, marker='s', s=6, color=colorList4[idc])
            lp_list.append(lp)
            sp_list.append(sp)
            ep_list.append(ep)
        ax1.annotate(figName, (0.5, 550), color='k',size=14,)
        plotLabs = lp_list+[ tuple(sp_list), tuple(ep_list)]
        legendnames =channelName+ ['analytical', r'log$_{\epsilon}^{error}$']
        ax1.legend(plotLabs,legendnames, scatterpoints=1, numpoints=1, handler_map={tuple: HandlerTuple(ndivide=None)},  loc='upper right', bbox_to_anchor=(1.6, 1.0), fontsize=12)
        #添加一个空的图例
        # ax1.legend(loc='upper right', bbox_to_anchor=(1.6, 1.0), fontsize=12)
        # ax1.legend(fontsize='small',
        #     markerscale =1, scatterpoints=1,
        #     loc=3,
        #     frameon=False,
        #     bbox_to_anchor=(1, -0.5),
        #     borderaxespad=0)

def plotRecMod(fig, ax1, figName, abLayerTop, thickVals, LayerColors):
    yTop = -5
    yBot = 10
    #填充各层
    with plt.style.context(['science',  'no-latex']):
        ax1.fill_between(thickVals, yTop, y2= abLayerTop, color='w')#6495ED
        ax1.fill_between(thickVals, y1=abLayerTop+thickVals*0, y2= abLayerTop+thickVals, color=LayerColors[1])
        ax1.fill_between(thickVals, y1=abLayerTop+thickVals, y2= yBot, color=LayerColors[2])

        #测线
        ax1.plot(thickVals, thickVals*0, '--', linewidth = 1, label ='measuring line', color='k')
        ax1.text(thickVals[int(np.size(thickVals)/8)], -0.8, 'EMI sensors', color='k')
        #上层
        ax1.text(3.5, -3.0, fr'$\chi_0$ = {0.0}, $\sigma_0$ = {1e-12} S/m',c='k')
        #红色
        ax1.text(3, 2.5, fr'$\chi_a$ = {1e-3}, $\sigma_a$ = {1e-5} S/m',c='w')
        #下层
        ax1.text(1, 8.0, fr'$\chi_0$ = {0.0}, $\sigma_1$ = {1e-6} S/m',c='w')

        ax1.annotate(figName, (0.35, -1.5), color='k',size=14,)
        ax1.set_xlim([np.min(thickVals),np.max(thickVals)])
        ax1.set_ylim([yTop-0.4,yBot])
        ax1.set_xlabel("Thickness of second layer(m)")
        ax1.set_ylabel('Depth(m)', labelpad = 7.)
        ax1.set_ylabel('Depth(m)', fontsize=12,)
        
        ax1.invert_yaxis()

def smallMod(fig, ax1,figName, yRange, depth, LayerColors):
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

        ax1.annotate('Air', (.75, -1.), c='k')
        ax1.annotate('Soil', (.75, depth[0]+2.), c='w')
        ax1.annotate('Bed', (.75, depth[1]+1.5), c='w')
        ax1.annotate(figName, (0.1, -3.5), color='k',size=14,)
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
        ax1.set_ylabel('Depth(m)')
        ax1.invert_yaxis()
        ax1.set_xticks([])#移除刻度线(数值)
        ax1.spines['right'].set_visible(True)
        ax1.spines['top'].set_visible(False)
        ax1.spines['bottom'].set_visible(False)
        ax1.tick_params(bottom=False,top=False,left=False,right=True)#移除刻度线(小尖尖)

if __name__== "__main__":
    outDir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'validity')
    onlyPlot = True
    if not os.path.exists(outDir):
        os.makedirs(outDir)
    saveFigFile = os.path.join(outDir, 'validity_fig.png')
    saveDataFile = os.path.join(outDir, 'validity_data.pkl')
    saveDataFile2 = os.path.join(outDir, 'validity_data copy.pkl')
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
    names = []
    for i in range(np.size(configration)):
        if configration[i] == 0:
            names.append("HCP"+str(offset[i]))
        else:
            names.append("PERP"+str(offset[i]))
    
    OPemi = np.hstack((OPemi, OPemi2))
    OPIempymod = np.hstack((OPIempymod, OPIempymod2))
    plot_channel = [6,7,2,3]
    OPemi = OPemi[:,plot_channel]
    OPIempymod = OPIempymod[:,plot_channel]
    names = np.array(names)[plot_channel].tolist()
    print(f"names:{names}")
    print(f"offset:{np.shape(offset)} OPemi: {np.shape(OPemi)}, lunar_M: {np.shape(OPIempymod)}")
    
    # for idd in range(np.size(xCoord)):
    #     print(f"thickness:{thickness_soil[idd]:.2f}, offset:{offsetX[2]:.2f},  lin:{OPemi[idd,2]:.4f}, ana:{OPIempymod[idd,2]:.4f}")

    channelName = names
    colorList4 = ['#E84445','#1999B2','#F39DA0', '#7DCE9B']

    plt.figure()
    ax1_ax2_xlim = [xCoord[0], xCoord[-1]]
    fig = plt.figure(figsize=(6,5), dpi=600)
    ax1 = plt.subplot2grid((4, 4), (0, 0), colspan=3, rowspan=3)
    ax2 = plt.subplot2grid((4, 4), (3, 0), colspan=3, rowspan=1)
    ax3 = plt.subplot2grid((8, 8), (4, 7), colspan=1, rowspan=4)
    # ax_lab = plt.subplot2grid((4, 4), (0, 3), colspan=1, rowspan=1)

    ax1.set_xlim(ax1_ax2_xlim)
    ax2.set_xlim(ax1_ax2_xlim)
    onlyPlotData_no_legend(fig, ax1, xCoord, OPemi, OPIempymod, channelName, colorList4, figName='(a)')

    #绘制模型集合
    depth = [ 0.3, 4.3]
    thickVals = xCoord
    plotRecMod(fig, ax2, figName='(b)', abLayerTop=0.15, thickVals=thickVals,
                        LayerColors=[diyColor.colorGroup1[0].hex,
                            diyColor.colorGroup1[-3].hex,
                            diyColor.colorGroup1[0].hex])
    retangleX = np.array([7, 7.3, 7.3, 7, 7])+0.7
    retangleY = [-5+0.2, -5+0.2, 10-0.2,10-0.2, -5+0.5]
    with plt.style.context(['science',  'no-latex']):
        ax2.plot(retangleX, retangleY,'-', c=diyColor.colorGroup1[3].hex,linewidth = 3,)

    #绘制单个模型样本
    smallMod(fig, ax3, figName='(c)', yRange=[-5 , 10], depth = [ 0.15, 7.15], 
            LayerColors=[diyColor.colorGroup1[0].hex,
                            diyColor.colorGroup1[-3].hex,
                            diyColor.colorGroup1[0].hex])

    # 跨图图标
    with plt.style.context(['science',  'no-latex']):
        bbox_args = dict(boxstyle="round", fc="lightgreen")
        arrow_args = dict(arrowstyle="fancy", color='r')
        ax1.annotate('',
                    xy=(1, 10), xycoords=ax3.transData,#跨子图设置
                    xytext=(7.8, 10), textcoords=ax2.transData,
                    bbox=bbox_args,
                    arrowprops=dict(connectionstyle="arc3, rad=0.6",
                                    **arrow_args,
                                    ))

    fig.savefig(saveFigFile, dpi=600, bbox_inches='tight')
    # axLegnd

