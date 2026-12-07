import matplotlib as mpl
import matplotlib.pyplot as plt
import scienceplots

plt.style.use(["science"])
mpl.use("pgf")

params = {
    "font.family": "serif",
    "text.usetex": True,
    "pgf.rcfonts": False,
    "pgf.texsystem": "xelatex",
    "pgf.preamble": "\n".join(
        [
            r"\usepackage{fontspec, xeCJK}",
            # r"\setmainfont{Times New Roman}",
            r"\setCJKmainfont{SimSong}",
            r"\setCJKsansfont{Hei}",
        ]
    ),
}
mpl.rcParams.update(params)

x = [1, 2, 3, 4, 5, 6]
y = [1, 4, 9, 16, 25, 36]
plt.figure()
plt.plot(x, y)
plt.title("中文标题 xyz 123")
plt.savefig("test.pdf")