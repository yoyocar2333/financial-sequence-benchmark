"""Original framework and four-cohort overview, integrated at unchanged 8.5pt figure type."""
import argparse
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

def main(out):
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8.5,'svg.fonttype':'none'})
    fig,ax=plt.subplots(figsize=(5.45,1.8));fig.subplots_adjust(0,0,1,1)
    ax.set(xlim=(0,1),ylim=(0,1));ax.axis('off')
    ax.text(.5,.96,'Market cohorts: AAPL/TSLA; news: Apple only',ha='center',va='center',weight='bold')
    widths=[.19,.31,.27,.23];xs=[0,.19,.50,.77,1]
    heads=['Experiment','Fit / development','Evaluation / sample','Critical control']
    data=[['Technical','2012–22; 2023 H1 stop\n2023 H2 calibrate','2024–25\n482 dates / stock','Representation'],
          ['Accounting','Same market calendar','2024–25\n482 dates / stock','Same-weight\nconstant'],
          ['Matched\naccounting','Expanding fits, fixed config\nNo repeated search','2017–22\n1,450 dates / stock','Zero / duplicated\nvalues'],
          ['Apple news','2023 fit\n2024 select / calibrate','2025: 230 dates\n65 extremes; 22 thinned','Density /\nhistorical prior']]
    for j,head in enumerate(heads):
        ax.add_patch(Rectangle((xs[j],.80),widths[j],.10,facecolor='#dce6ed',edgecolor='#71818d',lw=.5))
        ax.text((xs[j]+xs[j+1])/2,.85,head,ha='center',va='center')
    for i,row in enumerate(data):
        y=.80-(i+1)*.15
        for j,value in enumerate(row):
            ax.add_patch(Rectangle((xs[j],y),widths[j],.15,facecolor='#f1f5f7' if i%2==0 else 'white',edgecolor='#71818d',lw=.5))
            ax.text((xs[j]+xs[j+1])/2,y+.075,value,ha='center',va='center',linespacing=1.0)
    for x in [.095,.50,.885]:
        ax.annotate('',xy=(x,.10),xytext=(x,.195),arrowprops={'arrowstyle':'->','lw':.7,'color':'#536777'})
    ax.text(.5,.065,'Raw / calibrated forecasts → scores and paired uncertainty → interpretation',ha='center',va='center')
    out.mkdir(parents=True,exist_ok=True)
    fig.savefig(out/'framework.png',dpi=240);fig.savefig(out/'framework.svg');plt.close(fig)
    svg=out/'framework.svg';svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines())+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);main(p.parse_args().out)
