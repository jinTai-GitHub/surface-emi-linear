from distutils.command.config import config
import sys,os
import time 
sys.path.append(os.path.dirname(os.path.abspath(__file__))+"/../")
import module.lineEMI as emi
import numpy as np
from moonExp00_func import *
import eval_IPOP_empymod_func as eval_IPOP
from tqdm import tqdm #for 进度条
import pickle

if __name__ == "__main__":
    outDir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'validity')
    onlyPlot = True
    isDay =False
    if not os.path.exists(outDir):
        os.makedirs(outDir)
    saveDataFile = os.path.join(outDir, 'validity_data_3And6.pkl')
    lunar_air_rho_day = 1e6
    lunar_air_rho_night = 1e12
    lunar_soil_rho = 1e4
    lunar_base_rho = 1e5

    if isDay:
        lunar_air_rho = lunar_air_rho_day
    else:
        lunar_air_rho = lunar_air_rho_night

    lunar_air_chi = 0.0
    lunar_soil_chi = 1e-3
    lunar_base_chi = 0.0

    lunar_air_mu =1.0+lunar_air_chi
    lunar_soil_mu =1.0+lunar_soil_chi
    lunar_base_mu =1.0+lunar_base_chi

    ySize = xSize = 201
    zSize = 100
    xCoord = np.linspace(-20, 20, xSize)
    yCoord = xCoord.copy()
    zCoord = np.linspace(0.0, 15, (zSize+1))
    channelSize = 4
    sHeight = np.array([-0.2, -0.2, -0.2, -0.2,])
    offsetX = np.array([3.0, 3.1, 6.0, 6.1])
    offsetY = np.zeros(np.shape(offsetX))
    configration = np.array([0, 1, 0, 1],dtype=np.uint64)

    sysN1 = emi.cyEMI(xCoord,yCoord,zCoord,sHeight,
                        offsetX = offsetX,
                        offsetY = offsetY,
                        configration =configration,
                        sourceI = 1.0,
                        sourceArea =1.0,
                        sourceFreq =9000,
                        airSigma = 1.0/lunar_air_rho) 
    sysN1.genSenstiveMatrixIP()
    chiMod =np.zeros((zSize, ySize, xSize), dtype=np.complex128)
    rhoMod =np.ones((zSize, ySize, xSize), dtype=np.complex128)*1e3
    sysN1.setSigmaTotal(1/rhoMod)
    thickness_soil = np.zeros(zSize)
    dz = zCoord[1]-zCoord[0]
    saveObsPPM = np.zeros((zSize, channelSize), dtype=np.float64)
    lunar_T = np.zeros((zSize, channelSize), dtype=np.float64)
    lunar_I = np.zeros((zSize, channelSize), dtype=np.float64)
    lunar_M = np.zeros((zSize, channelSize), dtype=np.float64)
    lunar_C = np.zeros((zSize, channelSize), dtype=np.float64)
    for idepth in tqdm(range (zSize)):
        chiMod *=0
        chiMod[0:idepth+1, :, :] = lunar_soil_chi
        thickness_soil[idepth] = (idepth+1)*dz
        sysN1.setChiTotal(chiMod)
        sysN1.forwardIP()
        preData = sysN1.getPreDataIP()
        saveObsPPM[idepth, :] = 1e6*np.real(preData[:, int(ySize/2)-1, int(xSize/2)-1]).T

        for idc in range (channelSize):
            thickness = thickness_soil[idepth]
            if idc==0 or idc==2:
                theta = 90 # 纬度
            else:
                theta = 0 # 经度
            (lunar_T[idepth,idc], lunar_I[idepth,idc],
                lunar_M[idepth,idc], lunar_C[idepth,idc])=eval_IPOP.evaluateIP2(
                    depth=np.array([0., thickness]), 
                    elecRhos=np.array([lunar_air_rho, lunar_soil_rho, lunar_base_rho]),
                    bg_elecRhos=np.array([lunar_air_rho, lunar_base_rho, lunar_base_rho]), 
                    magMu=np.array([lunar_air_mu, lunar_soil_mu, lunar_base_mu]),
                    bg_magMu=np.array([lunar_air_mu, lunar_base_mu, lunar_base_mu]),
                    freq=9000, 
                    src=np.array([0, 0, -0.2, 0, 90]),
                    rec=np.array([offsetX[idc], 0, -0.2, 0, theta]) )
        printID = 3
        print(f"thickness:{thickness_soil[idepth]:.2f}, lin:{saveObsPPM[idepth, printID]:.4f}, ana:{lunar_M[idepth,printID]:.4f}, diff:{(lunar_M[idepth,printID]-saveObsPPM[idepth, printID])/lunar_M[idepth,printID]:.4f}")
    pickle.dump([xCoord, yCoord, zCoord, sHeight, configration, offsetX, offsetY, thickness_soil, saveObsPPM, lunar_T, lunar_I, lunar_M, lunar_C], open(saveDataFile, 'wb'))
    print(f"save data to {saveDataFile}")
