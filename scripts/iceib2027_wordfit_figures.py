"""Compact original diagrams at unchanged 8.5pt type and identical aggregate data."""
import argparse,csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

def save(fig,out,name):
    fig.savefig(out/(name+'.png'),dpi=240,metadata={'Software':'Matplotlib; frozen aggregate display'})
    fig.savefig(out/(name+'.svg'),metadata={'Date':None});plt.close(fig)
    p=out/(name+'.svg');p.write_text('\n'.join(l.rstrip()for l in p.read_text().splitlines())+'\n')

def main(bundle):
    out=bundle/'figures';out.mkdir(exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8.5,'svg.fonttype':'none','svg.hashsalt':'ICEIB-wordfit-v2'})
    fig,ax=plt.subplots(figsize=(5.45,1.30));fig.subplots_adjust(0,0,1,1);ax.set(xlim=(0,392.4),ylim=(0,93.6));ax.axis('off')
    ax.text(196.2,88.5,'Cohorts and source-specific controls',ha='center',va='center',weight='bold')
    cards=[('Technical',['Fit 2012–22','2023 H1 stop/H2 cal','Test 2024–25','482 dates/stock','Representation']),
        ('Accounting',['Same market split','Test 2024–25','482 dates/stock','Same-weight','constant']),
        ('Matched content',['Fixed expanding fits','No repeated search','2017–22','1,450 dates/stock','Zero/duplicate values']),
        ('Apple news',['2023 fit','2024 select/cal.','2025: 230 dates','65 events; 22 thinned','Density/prior'])]
    for i,(title,lines)in enumerate(cards):
        x=i*98.1;ax.add_patch(Rectangle((x+.5,17),97.1,66,facecolor='#f3f6f8',edgecolor='#728594',lw=.5))
        ax.text(x+49.05,76.5,title,ha='center',va='center',weight='bold')
        for j,line in enumerate(lines):ax.text(x+49.05,64-j*9.2,line,ha='center',va='center')
    ax.text(196.2,8,'Paired raw/calibrated losses → controls → interpretation',ha='center',va='center')
    fig.canvas.draw();renderer=fig.canvas.get_renderer()
    for text in ax.texts:
        b=text.get_window_extent(renderer);assert b.x0>=0 and b.y0>=0 and b.x1<=fig.bbox.width and b.y1<=fig.bbox.height,'Clipped framework text: '+text.get_text()
    save(fig,out,'framework')
    with (bundle/'tables/CALIBRATION_FIGURE_UNROUNDED.csv').open()as f:data=list(csv.DictReader(f))
    values={(r['model'],r['version']):r for r in data};blue='#276385';orange='#bb5724'
    fig,(ax,bx)=plt.subplots(1,2,figsize=(5.45,2.10),gridspec_kw={'width_ratios':[1,1.05]})
    fig.subplots_adjust(left=.15,right=.99,bottom=.26,top=.83,wspace=.65)
    for model,y in [('lstm',3),('mamba',1)]:
        for key,off in [('constant',.25),('fusion',-.25)]:
            r=values[model,'raw'];c=values[model,'calibrated'];a=float(r[key+'_Brier']);b=float(c[key+'_Brier'])
            ax.plot([b,a],[y+off,y+off],color='#555',lw=1)
            ax.scatter([a],[y+off],marker='s',s=25,facecolor='white',edgecolor='#333',zorder=3)
            ax.scatter([b],[y+off],marker='o',s=25,color='#333',zorder=3)
        pct=float(values[model,'raw']['within_fusion_calibration_reduction_percent'])
        ax.text(.245,y+.68,model.upper()if model=='lstm'else'Mamba',ha='left',va='center',weight='bold')
        ax.text(.260,y+.68,f'{pct:.2f}% ↓',ha='right',va='center')
        for version,off,color,mark in [('raw',.21,blue,'s'),('calibrated',-.21,orange,'o')]:
            r=values[model,version];p=float(r['benefit'])*1000;lo=float(r['CI_low'])*1000;hi=float(r['CI_high'])*1000
            bx.errorbar(p,y+off,xerr=[[p-lo],[hi-p]],fmt=mark,color=color,ms=4,capsize=2,lw=1)
    ax.set(xlim=(.2445,.260),ylim=(.15,4.02),yticks=[3.25,2.75,1.25,.75],yticklabels=['Constant','Fusion','Constant','Fusion'],xticks=[.245,.250,.255,.260],xlabel='Brier loss (local range)')
    bx.axvline(0,color='#555',lw=.8,ls='--');bx.set(xlim=(-11,5),ylim=(.15,4.02),yticks=[3,1],yticklabels=['LSTM','Mamba'],xticks=[-10,-5,0,5],xlabel='Fusion benefit (10⁻³ Brier)')
    ax.set_title('(a) Calibration',loc='left',fontsize=8.5,pad=8);bx.set_title('(b) Fusion vs. constant',loc='left',fontsize=8.5,pad=8)
    for a in [ax,bx]:a.tick_params(axis='y',length=0);a.spines[['top','right']].set_visible(False);a.grid(axis='x',lw=.4,alpha=.18)
    save(fig,out,'calibration_fusion')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);main(p.parse_args().bundle)
