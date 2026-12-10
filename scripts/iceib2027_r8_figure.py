"""Original scientific figure from archived aggregate losses and block-60 intervals."""
import argparse,csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

def main(bundle):
    with (bundle/'tables/CALIBRATION_FIGURE_UNROUNDED.csv').open()as f:data=list(csv.DictReader(f))
    byid={(r['model'],r['version']):r for r in data}
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8.5,'svg.fonttype':'none','svg.hashsalt':'ICEIB2027-R8-frozen-aggregates'})
    blue='#276385';orange='#bb5724'
    fig,(ax,bx)=plt.subplots(1,2,figsize=(5.45,2.45),gridspec_kw={'width_ratios':[1,1.05]})
    fig.subplots_adjust(left=.15,right=.99,bottom=.22,top=.85,wspace=.65)
    for model,ybase in [('lstm',3),('mamba',1)]:
        for key,offset,color in [('constant',.25,blue),('fusion',-.25,orange)]:
            y=ybase+offset;r=byid[model,'raw'];c=byid[model,'calibrated']
            a=float(r[key+'_Brier']);b=float(c[key+'_Brier'])
            ax.plot([b,a],[y,y],color=color,lw=1.2)
            ax.scatter([a],[y],marker='s',s=28,facecolor='white',edgecolor=color,zorder=3)
            ax.scatter([b],[y],marker='o',s=28,color=color,zorder=3)
        pct=float(byid[model,'raw']['within_fusion_calibration_reduction_percent'])
        ax.text(.2530,ybase-.68,f'Fusion reduction: {pct:.2f}%',ha='center',va='center',fontsize=8.5)
        for version,off,color,marker in [('raw',.21,blue,'s'),('calibrated',-.21,orange,'o')]:
            r=byid[model,version];point=1000*float(r['benefit']);lo=1000*float(r['CI_low']);hi=1000*float(r['CI_high'])
            bx.errorbar(point,ybase+off,xerr=[[point-lo],[hi-point]],fmt=marker,color=color,ms=4.5,capsize=2,lw=1)
    ax.set(xlim=(.2445,.260),ylim=(.05,3.8),yticks=[3.25,2.75,1.25,.75],yticklabels=['Constant','Fusion','Constant','Fusion'],xticks=[.245,.250,.255,.260],xlabel='Brier loss (local range)')
    ax.text(.245,3.62,'LSTM',ha='left',va='center',weight='bold')
    ax.text(.245,1.62,'Mamba',ha='left',va='center',weight='bold')
    ax.tick_params(axis='x',labelsize=8.5);ax.tick_params(axis='y',length=0)
    ax.set_title('(a) Calibration effects',loc='left',fontsize=8.5,pad=10)
    handles=[Line2D([0],[0],marker='s',color='none',markeredgecolor='#444',markerfacecolor='white',label='Raw'),Line2D([0],[0],marker='o',color='none',markerfacecolor='#444',label='Calibrated')]
    ax.legend(handles=handles,loc='center',bbox_to_anchor=(.50,.51),ncol=2,frameon=False,fontsize=8.5,handletextpad=.3,columnspacing=.6,borderaxespad=0)
    bx.axvline(0,color='#555',lw=.85,ls='--')
    bx.set(xlim=(-11,5),ylim=(.05,3.8),yticks=[3,1],yticklabels=['LSTM','Mamba'],xticks=[-10,-5,0,5],xlabel='Fusion benefit (10⁻³ Brier)')
    bx.tick_params(axis='y',length=0);bx.set_title('(b) Matched-constant gains',loc='left',fontsize=8.5,pad=10)
    bx.legend(handles=[Line2D([0],[0],color=blue,marker='s',label='Raw'),Line2D([0],[0],color=orange,marker='o',label='Calibrated')],loc='center',bbox_to_anchor=(.50,.51),ncol=1,frameon=False,fontsize=8.5,borderaxespad=0)
    for a in [ax,bx]:
        a.spines[['top','right']].set_visible(False);a.grid(axis='x',lw=.4,alpha=.18)
    out=bundle/'figures';out.mkdir(exist_ok=True)
    fig.savefig(out/'calibration_fusion.png',dpi=240,metadata={'Software':'Matplotlib; frozen aggregate replay'})
    fig.savefig(out/'calibration_fusion.svg',metadata={'Date':None});plt.close(fig)
    svg=out/'calibration_fusion.svg'
    svg.write_text('\n'.join(line.rstrip()for line in svg.read_text().splitlines())+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);main(p.parse_args().bundle)
