import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
def diagram(name, blocks, feedback="divider /N", title=""):
    fig,ax=plt.subplots(figsize=(6.2,2.1)); ax.set_xlim(0,10); ax.set_ylim(0,3.4); ax.axis("off")
    n=len(blocks); w=8.6/n
    for i,b in enumerate(blocks):
        x=0.7+i*w
        ax.add_patch(FancyBboxPatch((x,1.5),w-0.35,1.0,boxstyle="round,pad=0.05",fc="#eef3f8",ec="#3a6ea5"))
        ax.text(x+(w-0.35)/2,2.0,b,ha="center",va="center",fontsize=8)
        if i<n-1: ax.annotate("",xy=(x+w-0.3,2.0),xytext=(x+w-0.35+0.02,2.0),arrowprops=dict(arrowstyle="->"))
    ax.text(0.35,2.0,"REF",fontsize=8,ha="center"); ax.text(9.7,2.0,"OUT",fontsize=8,ha="center")
    ax.annotate("",xy=(1.0,1.45),xytext=(8.9,1.45),arrowprops=dict(arrowstyle="->",connectionstyle="arc3,rad=0.18",color="#d95f02"))
    ax.text(5,0.55,feedback,ha="center",fontsize=8,color="#d95f02")
    ax.set_title(title,fontsize=9)
    fig.savefig(ROOT/f"paper/{name}.png",dpi=220,bbox_inches="tight"); plt.close(fig)
diagram("diag_cppll",["PFD","Charge\npump","Loop\nfilter","VCO"],"divider /N","Charge-pump PLL")
diagram("diag_frac",["PFD","CP / DTC\ncancel","Loop\nfilter","VCO"],"DSM multi-modulus divider","Fractional-N PLL with DTC cancellation")
diagram("diag_adpll",["TDC","Digital loop\nfilter","DCO"],"divider + DSM","All-digital PLL")
diagram("diag_sspll",["SSPD\n(sampler)","Gm / CP","Loop\nfilter","VCO"],"no divider in phase path; FLL assists lock","Sub-sampling PLL")
diagram("diag_ilpll",["Pulse\ngenerator","Injection\ndevice","Oscillator"],"background PLL centers free-running frequency","Injection-locked PLL / clock multiplier")
diagram("diag_mdll",["Phase\nselector","Delay\nline","Output\nmux"],"reference edge replaces delayed edge every N cycles","Multiplying DLL")
diagram("diag_bbpll",["Bang-bang\nPD (1-bit)","Digital loop\nfilter","DCO"],"divider /N","Bang-bang PLL")
diagram("diag_cascaded",["Loop 1:\nfrac-N + cancel","Loop 2:\nSSPLL clean-up","VCO"],"each stage strikes its own noise balance","Cascaded PLL")
diagram("diag_ros",["Multi-phase\nreference","Oversampled\nPD","Filter","VCO"],"phase compared several times per reference period","Reference-oversampling PLL")
print("ok")
