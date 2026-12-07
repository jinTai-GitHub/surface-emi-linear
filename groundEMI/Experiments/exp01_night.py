from distutils.command.config import config
import sys,os
import time 
FILEPATH = os.path.dirname(os.path.abspath(__file__))
sys.path.append(FILEPATH+"/../")
import module.lineEMI as emi
import numpy as np
from moonExp00_func import *

if __name__ == "__main__":
    outDataPrefix = "moonSunExp01_"
    isPlotDisWeight = True
    isOnlyPlotFigure = False
    isSTRUCTURED_GRID = True #结构化网格
    plotFigure_dpi = 300
    outDir = os.path.join(FILEPATH, 'moonData')
    if not os.path.exists(outDir):
        os.makedirs(outDir)
    saveDataFile = os.path.join(FILEPATH, 'moonData', outDataPrefix+"plotData.pkl")
    saveVtkFile  = os.path.join(FILEPATH, 'moonData', outDataPrefix+'ground.vtk')
    saveObsFigureFile = os.path.join(FILEPATH, 'moonData', outDataPrefix+'obsData.png')
    saveObsFigureFile_02 = os.path.join(FILEPATH, 'moonData', outDataPrefix+'obsData_02.png')
    saveObsFigureFile_onlyname = os.path.join(FILEPATH, 'moonData', outDataPrefix+'obsData') 
    saveErrorFile = os.path.join(FILEPATH, 'moonData', outDataPrefix+'obsError.png')
    saveDisWeightFile = os.path.join(FILEPATH, 'moonData', outDataPrefix+'disWeight.png')
    saveInvModFigure = os.path.join(FILEPATH, 'moonData', outDataPrefix+'invMod.png')
    saveModFigure = os.path.join(FILEPATH, 'moonData', outDataPrefix+'trueMod.png')

    ySize = xSize = 201
    zSize = 40
    xCoord = np.linspace(-20, 20, xSize)
    yCoord = xCoord.copy()
    zCoord = np.linspace(0.0, 4, (zSize+1))
    channelSize = 4
    sHeight = np.array([-0.2, -0.2, -0.2, -0.2, -0.2, -0.2])
    offsetX = np.array([1.0, 1.1, 2.0, 2.1, 3.0, 3.1])
    configration = np.array([0, 1, 0, 1, 0, 1],dtype=np.uint64)


# generate cube && model
    cubesNum = 6
    cubesRangeYmin = -3
    cubesRangeYmax = 3
    cubesTop = 0.5
    midID = int(cubesNum/2)
    cubesList =[]
    plotXList=[]
    plotYList=[]
    #eval From cube Range
    plotXIds = np.array([2, 3, 3,2,2])+2
    plotYIds = np.array([0,0, 1,1,0])
    chiMod =np.zeros((zSize, ySize, xSize), dtype=np.complex128)
    for idcube in range(cubesNum):
        cubeRangeZmin = idcube*0.3+cubesTop
        cubeRangeZmax = cubeRangeZmin + 0.3
        cubeRangeXmin = (idcube-midID)*3 
        cubeRangeXmax = cubeRangeXmin + 1.5
        cubeRange = np.array([cubeRangeZmin, cubeRangeZmax, cubesRangeYmin, cubesRangeYmax, cubeRangeXmin, cubeRangeXmax])
        cubesList.append(cubeRange)
        assignCube(chiMod, cubeRange, zCoord, yCoord, xCoord, 1e-3)
        plotXList.append(cubeRange[plotXIds])
        plotYList.append(cubeRange[plotYIds])

    offsetY = np.zeros(np.shape(offsetX))

    if isOnlyPlotFigure:
        plotInvModSlice(xCoord, zCoord, plotXList, plotYList, np.real(chiMod[:, int(ySize/2), :]), saveInvModFigure,plotFigure_dpi)
        print(f"this call only plot figure, now finished and would exit...")
        exit()

    sysN1 = emi.cyEMI(xCoord,yCoord,zCoord,sHeight,
                        offsetX = offsetX,
                        offsetY = offsetY,
                        configration =configration,
                        sourceI = 1.0,
                        sourceArea =1.0,
                        sourceFreq =9000,
                        airSigma = 1e-12)
    sysN1.setChiTotal(chiMod)
    sysN1.setSigmaTotal(chiMod*200)
    t1 = time.time()
    sysN1.genSenstiveMatrixIP()
    sysN1.forwardIP()
    preData = sysN1.getPreDataIP()
    t2=time.time()
    print('正演耗时: %.4f s' % ((t2-t1)))

    outPPM = np.real(sysN1.getPreDataIP())
    noise = np.abs(0.03*outPPM)
    noiseData = np.random.normal(0, noise, outPPM.shape)
    outPPM = outPPM + noiseData
    

    obsHCP1 = outPPM[0,:,:]*1e6
    obsPERPx1 = outPPM[1,:,:]*1e6
    obsHCP2 = outPPM[2,:,:]*1e6
    obsPERPx2 = outPPM[3,:,:]*1e6
    plotObsData(xCoord, yCoord, obsHCP1.T, obsHCP2.T, saveObsFigureFile)
    plotObsData(xCoord, yCoord, obsPERPx1.T, obsPERPx2.T, saveObsFigureFile_02)


    t1 = time.time()
    sysN1.setObserveData(outPPM.astype(np.complex128), (outPPM*0.0).astype(np.complex128))
    # sysN1.setLambda(0.5, 0.5, 0.5, 0.2)
    sysN1.setLambda(2e-2, 5e-1, 5e-1, 2e-1)
    sysN1.invertionIP()
    invModel = sysN1.getInvModChi()
    t2=time.time()
    print('反演耗时: %.4f s' % ((t2-t1)))

    plotInvModSlice(xCoord, zCoord, plotXList, plotYList, np.real(invModel[:, int(ySize/2), :]), saveInvModFigure,plotFigure_dpi)

    #重建数据
    sysN1.setChiTotal(sysN1.getInvModChi().copy())
    sysN1.genSenstiveMatrixIP()
    sysN1.forwardIP()

    reconsPPM = np.real(sysN1.getPreDataIP())
    reconsHCP1 = reconsPPM[0,:,:]*1e6
    reconsPERPx1 = reconsPPM[1,:,:]*1e6
    reconsHCP2 = reconsPPM[2,:,:]*1e6
    reconsPERPx2 = reconsPPM[3,:,:]*1e6
    plotObsData(xCoord, yCoord, obsHCP1.T, reconsHCP1.T, saveObsFigureFile_onlyname+'HCP1.png',plotFigure_dpi)
    plotObsData(xCoord, yCoord, obsPERPx1.T, reconsPERPx1.T, saveObsFigureFile_onlyname+'PERPx1.png',plotFigure_dpi)
    plotObsData(xCoord, yCoord, obsHCP2.T, reconsHCP2.T, saveObsFigureFile_onlyname+'HCP2.png',plotFigure_dpi)
    plotObsData(xCoord, yCoord, obsPERPx2.T, reconsPERPx2.T, saveObsFigureFile_onlyname+'PERPx2.png',plotFigure_dpi)
    plotRelError(xCoord, yCoord, obsHCP1.T, reconsHCP1.T, saveObsFigureFile_onlyname+'HCP1err.png',plotFigure_dpi)
    plotRelError(xCoord, yCoord, obsPERPx1.T, reconsPERPx1.T, saveObsFigureFile_onlyname+'PERPx1err.png',plotFigure_dpi)
    plotRelError(xCoord, yCoord, obsHCP2.T, reconsHCP2.T, saveObsFigureFile_onlyname+'HCP2err.png',plotFigure_dpi)
    plotRelError(xCoord, yCoord, obsPERPx2.T, reconsPERPx2.T, saveObsFigureFile_onlyname+'PERPx2err.png',plotFigure_dpi)

    print(f"invMod:{invModel.shape}")
    saveVTKFile(xCoord, yCoord, zCoord, np.real(chiMod)*1e3, np.real(invModel)*1e3, saveObsFigureFile_onlyname+'invMod.vtk')