"""Original, static scientific framework diagram; no third-party images."""
import argparse
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

def main(out):
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8.5,'svg.fonttype':'none'})
    fig,ax=plt.subplots(figsize=(5.45,1.25));fig.subplots_adjust(0,0,1,1);ax.set(xlim=(0,1),ylim=(0,1));ax.axis('off')
    def box(x,y,w,h,text,color='#edf1f4'):
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.005,rounding_size=0.008',linewidth=.6,edgecolor='#536777',facecolor=color))
        ax.text(x+w/2,y+h/2,text,ha='center',va='center')
    def arrow(a,b):ax.annotate('',xy=b,xytext=a,arrowprops={'arrowstyle':'->','lw':.7,'color':'#536777'})
    box(.015,.79,.97,.17,'Information augmentation → reference and candidate forecasts')
    branches=[(.015,'Technical indicators\nRepresentation'),(.345,'Accounting\nShrinkage, metadata, values'),(.675,'News sentiment\nDensity, historical prior')]
    for x,t in branches:
        box(x,.39,.31,.27,t);arrow((x+.155,.79),(x+.155,.67));arrow((x+.155,.39),(x+.155,.28))
    box(.015,.04,.97,.23,'Raw/calibrated forecasts → Brier, AUC, paired uncertainty\n→ interpretation of gains',color='#f2f2ee')
    out.mkdir(parents=True,exist_ok=True);fig.savefig(out/'framework.png',dpi=220);fig.savefig(out/'framework.svg');plt.close(fig)
    svg=out/'framework.svg';svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines())+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);main(p.parse_args().out)
