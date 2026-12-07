# surface-emi-linear

**浅地表 / 近地表便携式电磁感应（EMI）三维线性近似正演与成像。**

面向地面（开放工作空间）布设的环–环 EMI 测量：把响应分解为感应 / 磁化 / 耦合三部分，
在低感应数条件下对磁化率（IP 响应）与电导率（OP 响应）异常做快速三维线性建模，
并用多道反卷积（MCD）做体素成像。

## 来源与致谢

本项目的线性近似思路来自以下工作：

> Guillemoteau, J., F.-X. Simon, G. Hulin, B. Dousteyssier, M. Dacko, and J. Tronicke, 2019,
> 3-D imaging of subsurface magnetic permeability/susceptibility with portable frequency domain
> electromagnetic sensors for near surface exploration: *Geophysical Journal International*, 219(3),
> 1773–1785. doi:[10.1093/gji/ggz382](https://doi.org/10.1093/gji/ggz382)

> **代码归属说明：** 本仓库代码是作者**依据该论文的文字描述与公式自行实现**的，
> **未使用也未复制原作者的代码或数据**。原论文仅作为方法参考。

## 相关论文

李金泰, 柳建新, 江世宇, 等. 低感应数电磁法在月球钛铁矿勘查中的应用[J].
中南大学学报（自然科学版）, 2025, 56(11).（本仓库是该项工作的正演与反演代码基础）

## 结构

```text
module/                 C++ 数值核心 + Cython 绑定
  lineEMI.pyx/.pxd      EMI 响应接口
  linearInv.cpp/h       线性反演内核
moonData/               月球算例数据（数据文件未随仓库发布）
exp01_night.py 等       月球浅表环境的昼夜对比算例
moonExp00_func.py       月球算例公共函数
plotobsData.py          观测数据绘图
```

`exp*.py` 是论文算例脚本；`moonData/` 只保留了路径结构，**大体量数据文件未纳入仓库**。

## 构建

```bash
cd module
python setup.py build_ext --inplace
```

依赖：Eigen3、FFTW3、Cython、eigency。⚠️ `setup.py` 中为当年本机绝对路径，需自行修改。

## 状态说明

**归档的研究代码，已不再维护。** 写于数年前，作者早已转向其它代码库。

- 数值部分是可信的：它产出过已发表的结果（见上）；
- 但**构建与运行环境已经漂移**——依赖路径、编译器版本、Cython 版本都需要按当前机器重新适配。
  今天想把它跑起来，大概率需要借助 AI 逐条梳理构建错误；
- 没有测试套件，没有 issue 支持，不保证能直接复现论文里的图；
- 保留了当年的 notebook 与脚本（已剥离输出），用于说明当时的实验流程。

如果你的目的是"看清楚怎么算的"，源码够用；如果你的目的是"拿来就能跑"，请预期需要自己动手。

## License

MIT
