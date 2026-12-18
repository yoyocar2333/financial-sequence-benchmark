"""Rebuild figures using public aggregates only."""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
COLORS = ['#aa4930','#146357','#3156a3','#84649c']
NAMES = ['Price','Difference','Simple return','Log return']
TARGETS = ['price','diff','return','log']
MODELS = ['Ridge','XGB','Mamba']
STOCKS = ['AAPL','TSLA']
METHODS = ['R1','R2','E10','E60','R4','R6']
plt.rcParams.update({'font.size':10,'axes.spines.right':False,'axes.spines.top':False,
                     'axes.titleweight':'bold','axes.titlecolor':'#1d3846',
                     'axes.labelcolor':'#294459','axes.axisbelow':True})


def finish(fig, name, title, note):
    fig.suptitle(title, fontsize=16, weight='bold',x=.04,y=.98,ha='left',color='#112f44')
    fig.text(.04,.02,note,fontsize=9,color='#374e5f')
    fig.tight_layout(rect=(.02,.06,.99,.925),h_pad=2,w_pad=2)
    fig.savefig(OUT/(name+'.png'),dpi=155)
    plt.close(fig)


def select(f, **criteria):
    for k,v in criteria.items():
        f = f[f[k].eq(v)]
    return f


def base_panels(metrics):
    fig, axes = plt.subplots(2,2,figsize=(11,7.5))
    for i,s in enumerate(STOCKS):
        for j,h in enumerate([1,5]):
            ax = axes[i,j]
            data = select(metrics,stock=s,h=h,method='R0')
            for k,t in enumerate(TARGETS):
                values = select(data,target=t).set_index('model').loc[MODELS].rmse
                ax.scatter(np.arange(3)+(k-1.5)*.13,100*values,label=NAMES[k],
                           color=COLORS[k],s=60,marker=['s','o','D','^'][k])
            walk = data[data.model.eq('Zero')].rmse.item()*100
            ax.axhline(walk,color='#364955',lw=1.2,ls='--',label='Random walk')
            ax.set_yscale('log')
            ax.set_ylim(walk*.7, data.rmse.max()*145)
            ax.set_xticks(range(3),MODELS)
            ax.set_yticks([x for x in (1,2,3,5,8,15,30,60,100) if ax.get_ylim()[0]<x<ax.get_ylim()[1]],
                          [str(x) for x in (1,2,3,5,8,15,30,60,100) if ax.get_ylim()[0]<x<ax.get_ylim()[1]])
            ax.minorticks_off()
            ax.set_ylabel('Return RMSE (%)   ·   log scale')
            ax.grid(axis='y',alpha=.2)
            ax.set_title(f'{s}    /    {h} session'+('s' if h>1 else ''))
    fig.legend(*axes[0,0].get_legend_handles_labels(),loc='upper center',
               bbox_to_anchor=(.5,.939),frameon=False,ncol=5)
    finish(fig,'targets','01    Target choice and the persistence benchmark',
           '2017–2022 development forecasts    /    Three expanding folds    /    Lower is better    /    Markers offset for visibility')


def residual_panels(data, acf, rolling):
    fig, axes = plt.subplots(2,2,figsize=(11,7.6))
    for i,s in enumerate(STOCKS):
        for j,h in enumerate([1,5]):
            ax = axes[i,j]
            rows = select(data,stock=s,h=h,fold='all',state='all',thin=False)
            ticks = []
            for m in MODELS:
                for k,t in enumerate(TARGETS):
                    row = select(rows,model=m,target=t).iloc[0]
                    pos = len(ticks)
                    ticks.append(f'{m}    {NAMES[k]}')
                    ax.plot([100*row.q05,100*row.q95],[pos,pos],color=COLORS[k],lw=2)
                    ax.scatter(row['median']*100,pos,color=COLORS[k],s=22)
            ax.set_yticks(range(12),ticks,fontsize=8)
            ax.set_title(f'{s}    /    h = {h}')
            ax.invert_yaxis()
            ax.axvline(0,ls=':',color='#233443')
            ax.set_xlabel('Return error (percentage points)')
            ax.grid(axis='x',alpha=.2)
    finish(fig,'distribution','02    Where do frozen models miss?',
           'Lines show the 5th to 95th percentiles. Dots mark medians. Positive error means the model forecast too little.')
    fig, axes = plt.subplots(2,3,figsize=(11.5,6.7),sharex=True,sharey=True)
    for i,s in enumerate(STOCKS):
        for j,m in enumerate(MODELS):
            ax = axes[i,j]
            for k,t in enumerate(TARGETS):
                rows = select(acf,stock=s,model=m,target=t,h=5)
                for thin in (False,True):
                    d = rows[rows.thin.eq(thin)].groupby('lag').acf.mean()
                    ax.plot(d.index,d,color=COLORS[k],lw=1.6,ls='--' if thin else '-',
                            label=None if thin else NAMES[k])
            ax.set_title(f'{s}    /    {m}')
            ax.axhline(0,color='#233443',lw=.7)
            ax.set_xticks([1,5,10,15,20])
            ax.grid(alpha=.15)
            if j==0:
                ax.set_ylabel('Mean within-fold ACF')
    fig.legend(*axes[0,0].get_legend_handles_labels(),loc='upper center',
               bbox_to_anchor=(.5,.94),frameon=False,ncol=4)
    finish(fig,'acf','03    Five-session errors with and without overlap',
           'Solid lines use daily origins. Dashed lines sample every fifth origin. One lag spans one observation in each series.')
    fig, axes = plt.subplots(2,3,figsize=(11.5,6.8),sharex=True)
    for i,s in enumerate(STOCKS):
        for j,m in enumerate(MODELS):
            ax = axes[i,j]
            for k,t in enumerate(TARGETS):
                z = select(rolling,stock=s,model=m,target=t,h=5)
                dt = pd.PeriodIndex(z.quarter,freq='Q')
                for year in [2017,2019,2021]:
                    mask = (dt.year>=year)&(dt.year<year+2)
                    ax.plot(dt[mask].to_timestamp(),z['mean'][mask]*100,color=COLORS[k],
                            label=NAMES[k] if year==2017 else None,lw=1.8)
            ax.set_title(f'{s}    /    {m}')
            ax.set_yscale('symlog',linthresh=1)
            ax.axhline(0,lw=.6,color='#233443')
            ax.grid(alpha=.15)
            if j==0:
                ax.set_ylabel('Return bias (pp, symlog)')
    fig.legend(*axes[0,0].get_legend_handles_labels(),loc='upper center',
               bbox_to_anchor=(.5,.94),frameon=False,ncol=4)
    finish(fig,'rolling','04    Five-session rolling residual bias',
           'Quarterly average of 60-origin trailing errors by issue date, shown after realization. Gaps mark version resets or fewer than 10 windows.')


def correction_panels(metrics, eq):
    fig, axes = plt.subplots(2,2,figsize=(11,8.3))
    for i,s in enumerate(STOCKS):
        for j,h in enumerate([1,5]):
            ax = axes[i,j]
            d = select(metrics,stock=s,h=h)
            z = d[d.model.isin(MODELS)].pivot(index=['model','target'],columns='method',values='msfe')
            z = z.loc[pd.MultiIndex.from_product([MODELS,TARGETS])]
            ratio = 100*(1-z[METHODS].div(z.R0,axis=0))
            ax.imshow(ratio,cmap='RdBu',norm=TwoSlopeNorm(0,-10,10),aspect='auto')
            ax.set_xticks(range(len(METHODS)),METHODS)
            ax.set_yticks(range(12),[f'{m}    {t}' for m in MODELS for t in NAMES],fontsize=8)
            for (y,x),v in np.ndenumerate(ratio.values):
                ax.text(x,y,f'{v:+.1f}',ha='center',va='center',fontsize=8,
                        color='white' if abs(v)>6 else '#172b3a')
            ax.set_title(f'{s}    /    h = {h}')
    finish(fig,'corrections','05    Does correction reduce mean squared error?',
           'Percent reduction from each frozen model. Blue indicates improvement, red indicates harm. Color saturates at ±10%. Values use full precision before rounding.')
    fig, axes = plt.subplots(2,3,figsize=(11.5,6.6))
    for i,h in enumerate([1,5]):
        for j,m in enumerate(MODELS):
            ax = axes[i,j]
            d = select(eq,h=h,model=m,method='R4').set_index('target').loc[TARGETS]
            ref = select(eq,h=h,model=m,method='R0').set_index('target').loc[TARGETS].msfe
            vals = d[['alignment','penalty','gain']].div(ref,axis=0)*100
            for k,name in enumerate(vals):
                ax.bar(np.arange(4)+.24*(k-1),vals[name],width=.24,
                       color=['#287596','#c55a34','#18815e'][k],label=name.capitalize())
            ax.axhline(0,lw=.7,color='#233443')
            ax.set_title(f'{m}    /    h = {h}')
            ax.set_xticks(range(4),['Price','Diff','Return','Log'])
            ax.set_yscale('symlog',linthresh=1)
            ax.grid(axis='y',alpha=.2)
            if j==0:
                ax.set_ylabel('% of base MSFE (symlog)')
    fig.legend(*axes[0,0].get_legend_handles_labels(),loc='upper center',
               bbox_to_anchor=(.5,.94),frameon=False,ncol=3)
    finish(fig,'alignment','06    Ridge correction and the cost of its size',
           'Equal-stock means    /    Alignment = 2ed    /    Penalty = d²    /    Net gain = alignment − penalty    /    Relative to uncorrected loss')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--tables',type=Path,default=ROOT/'tables')
    parser.add_argument('--out',type=Path,required=True)
    args = parser.parse_args()
    OUT = args.out
    OUT.mkdir(parents=True,exist_ok=True)
    def read(name):
        return pd.read_csv(args.tables/(name+'.csv'))
    metrics = select(read('metrics'),thin=False,fold='all')
    base_panels(metrics)
    residual_panels(read('diagnostics'),read('acf'),read('rolling'))
    correction_panels(metrics,select(read('equal_stock'),thin=False))
