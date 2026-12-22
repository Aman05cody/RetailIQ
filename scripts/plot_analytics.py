"""Render aggregate analytical figures only, after passing SQL/Python validation."""
from pathlib import Path
import argparse,json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter,FuncFormatter
ROOT=Path(__file__).resolve().parents[1]

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source",type=Path,default=ROOT/"reports/generated/analytics")
    ap.add_argument("--output",type=Path,default=ROOT/"reports/generated/analytics/charts")
    a=ap.parse_args()
    if json.loads((a.source/"python_reconciliation.json").read_text())["status"]!="PASS":
        raise ValueError("Refusing to chart unvalidated results")
    a.output.mkdir(parents=True,exist_ok=True)
    def rd(n):return pd.read_csv(a.source/(n+".csv"))
    plt.rcParams.update({"font.family":"DejaVu Sans","axes.spines.top":False,"axes.spines.right":False,
                         "axes.labelcolor":"#334155","text.color":"#172554","axes.titleweight":"bold",
                         "figure.facecolor":"white","axes.facecolor":"white"})
    def save(fig,name):
        fig.savefig(a.output/(name+".png"),dpi=160,bbox_inches="tight",facecolor="white")
        plt.close(fig)
    m=rd("v_monthly_sales"); m=m[m.complete_month.eq("t")]; x=pd.to_datetime(m.month_start)
    fig,ax=plt.subplots(figsize=(10,4.8),layout="constrained")
    ax.plot(x,m.merchandise_cents/100/1e6,marker="o",markersize=4,color="#136f77",label="Delivered merchandise sales")
    ax.plot(x,m.moving_avg_3m_cents/100/1e6,color="#e17b28",linestyle="--",label="3-month moving average")
    ax.set(title="Delivered merchandise sales | comparable months",ylabel="BRL millions")
    ax.grid(axis="y",alpha=.2); ax.legend(frameon=False,loc="upper left"); fig.autofmt_xdate()
    ax.text(0,-.24,"Jan 2017–Aug 2018 • Sparse 2016 and tail months excluded • Historical Olist data",transform=ax.transAxes,fontsize=9)
    save(fig,"monthly_sales")
    c=rd("v_category_performance").head(10)
    fig,ax=plt.subplots(figsize=(10,5.2),layout="constrained")
    ax.barh(c.category_name.str.replace("_"," "),c.merchandise_cents/100/1e6,color="#136f77")
    ax.invert_yaxis(); ax.set(xlabel="BRL millions",title="Top 10 categories by delivered merchandise sales")
    ax.grid(axis="x",alpha=.2)
    for y,v in enumerate(c.merchandise_cents/100/1e6): ax.text(v+.015,y,f"{v:.2f}",va="center",fontsize=9)
    ax.set_xlim(0,c.merchandise_cents.max()/100/1e6*1.13)
    save(fig,"top_categories")
    z=rd("v_cohort_retention")
    z=z[(z.complete_cohort.eq("t"))&(z.comparable_activity_month.eq("t"))&(z.observed.eq("t"))&(z.offset_month.between(1,12))]
    pivot=z.pivot(index="first_month",columns="offset_month",values="retention_rate")
    fig,ax=plt.subplots(figsize=(10,7),layout="constrained")
    cmap=plt.colormaps["YlGnBu"].copy(); cmap.set_bad("#e2e8f0")
    im=ax.imshow(pivot.to_numpy()*100,aspect="auto",cmap=cmap,vmin=0,vmax=max(.1,np.nanmax(pivot.to_numpy()*100)))
    ax.set_xticks(range(len(pivot.columns)),pivot.columns)
    ax.set_yticks(range(len(pivot.index)),[s[:7] for s in pivot.index])
    ax.set(title="Repeat-purchase cohort retention (months 1–12)",xlabel="Months since first observed delivered purchase",ylabel="Acquisition cohort")
    cb=fig.colorbar(im,ax=ax,shrink=.82,format=FuncFormatter(lambda v,_:f"{v:.1f}%"));cb.set_label("Share of original cohort")
    ax.text(0,-.1,"Grey = not observed within comparable window; month 0 excluded (100% by definition).",transform=ax.transAxes,fontsize=9)
    save(fig,"cohort_retention")
    q=rd("v_delivery_satisfaction"); q=q[q.delivery_group.isin(["On time","Late"])].set_index("delivery_group").loc[["On time","Late"]]
    fig,ax=plt.subplots(figsize=(7,4.6),layout="constrained")
    bars=ax.bar(q.index,q.avg_review_score,color=["#136f77","#e17b28"],width=.55)
    ax.bar_label(bars,labels=[f"{v:.2f}/5\n(n={n:,})" for v,n in zip(q.avg_review_score,q.reviewed_orders)],padding=4)
    ax.set_ylim(0,5.5); ax.set(ylabel="Mean representative review score",title="Late deliveries correlate with lower reviews")
    ax.grid(axis="y",alpha=.2)
    ax.text(0,-.15,"Delivered orders with valid representative review; observational association.",transform=ax.transAxes,fontsize=9)
    save(fig,"delivery_reviews")
if __name__=="__main__":main()
