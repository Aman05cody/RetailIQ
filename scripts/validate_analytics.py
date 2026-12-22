"""Independent pandas reconstruction and full-column comparisons with SQL exports."""
from pathlib import Path
import argparse,json
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]


def ratio(a,b):
    if np.isscalar(b): return a/b if b!=0 else np.nan
    return a/b.replace(0,np.nan)


def calculate(p):
    def read(name): return pd.read_csv(p/(name+".csv"),low_memory=False)
    order=read("fact_order")
    customer=read("dim_customer")
    products=read("dim_product")
    items=read("fact_item")
    payments=read("fact_payment")
    dates=read("dim_date")
    order=order.merge(customer[["customer_id","customer_unique_id","customer_state"]],on="customer_id",validate="many_to_one")
    order["purchase"]=pd.to_datetime(order.order_purchase_timestamp)
    order["month_start"]=order.purchase.dt.to_period("M").dt.to_timestamp()
    order["cancel"]=order.order_status.eq("canceled")
    d=order[order.is_delivered].copy()
    d["late_days"]=(pd.to_datetime(d.order_delivered_customer_date).dt.normalize()-pd.to_datetime(d.order_estimated_delivery_date).dt.normalize()).dt.days
    first=d.groupby("customer_unique_id").month_start.min()
    f=d.groupby("customer_unique_id").size()
    def money(x,col):return int(x[col].sum())
    def ntrue(x):return int(x.eq(True).sum())
    results={}
    ex=dict(placed_orders=len(order),delivered_orders=len(d),canceled_orders=int(order.cancel.sum()),
            unavailable_orders=int(order.order_status.eq("unavailable").sum()),
            merchandise_cents=money(d,"merchandise_cents"),freight_cents=money(d,"freight_cents"),
            payment_cents=money(d,"payment_cents"),aov_eligible_orders=int(d.merchandise_cents.count()),
            on_time_eligible_orders=int(d.on_time.count()),on_time_orders=ntrue(d.on_time),
            delivery_eligible_orders=int(d.delivery_days.count()),avg_delivery_days=d.delivery_days.mean(),
            reviewed_orders=int(d.review_score.count()),avg_review_score=d.review_score.mean(),
            purchasing_customers=len(f),repeat_customers=int(f.ge(2).sum()))
    ex.update(aov_cents=ratio(ex["merchandise_cents"],ex["aov_eligible_orders"]),
              repeat_rate=ratio(ex["repeat_customers"],ex["purchasing_customers"]),
              cancellation_rate=ratio(ex["canceled_orders"],ex["placed_orders"]),
              on_time_rate=ratio(ex["on_time_orders"],ex["on_time_eligible_orders"]))
    results["v_executive"]=pd.DataFrame([ex])
    months=pd.date_range(order.month_start.min(),order.month_start.max(),freq="MS")
    monthly=[]
    for m in months:
        all_m=order[order.month_start.eq(m)]; delivered=d[d.month_start.eq(m)]
        freq=delivered.groupby("customer_unique_id").size()
        row=dict(month_start=m.strftime("%Y-%m-%d"),complete_month=False,
                 placed_orders=len(all_m),delivered_orders=len(delivered),canceled_orders=int(all_m.cancel.sum()),
                 merchandise_cents=money(delivered,"merchandise_cents"),aov_eligible_orders=int(delivered.merchandise_cents.count()),
                 purchasing_customers=len(freq),repeat_customers=int(freq.ge(2).sum()),new_customers=int(first.eq(m).sum()))
        row["aov_cents"]=ratio(row["merchandise_cents"],row["aov_eligible_orders"])
        row["repeat_rate"]=ratio(row["repeat_customers"],row["purchasing_customers"])
        row["cancellation_rate"]=ratio(row["canceled_orders"],row["placed_orders"])
        monthly.append(row)
    # Use a normalized calendar month set rather than timestamp hash compatibility.
    month_df=pd.DataFrame(monthly)
    screened = dates.is_complete_purchase_month & pd.to_datetime(dates.month_start).between("2017-01-01","2018-08-01")
    full_months=set(pd.to_datetime(dates.loc[screened,"month_start"]).dt.strftime("%Y-%m-%d"))
    month_df["complete_month"]=month_df.month_start.isin(full_months)
    for lag,name in [(1,"mom_growth"),(12,"yoy_growth")]:
        prev=month_df.merchandise_cents.shift(lag)
        month_df[name]=ratio(month_df.merchandise_cents-prev,prev).where(month_df.complete_month & month_df.complete_month.shift(lag,fill_value=False))
    month_df["moving_avg_3m_cents"]=month_df.merchandise_cents.rolling(3).mean().where(month_df.complete_month.astype(int).rolling(3).sum().eq(3))
    results["v_monthly_sales"]=month_df
    annual=month_df.assign(year=month_df.month_start.str[:4].astype(int)).groupby("year",as_index=False).agg(
        complete_months=("complete_month","sum"),placed_orders=("placed_orders","sum"),delivered_orders=("delivered_orders","sum"),merchandise_cents=("merchandise_cents","sum"))
    annual["yoy_growth"]=ratio(annual.merchandise_cents-annual.merchandise_cents.shift(),annual.merchandise_cents.shift()).where(annual.complete_months.eq(12)&annual.complete_months.shift().eq(12))
    results["v_annual_sales"]=annual
    end=pd.Timestamp(max(full_months))+pd.offsets.MonthBegin(1)
    r=d[d.purchase.lt(end)].groupby("customer_unique_id",as_index=False).agg(last=("purchase","max"),frequency=("order_id","size"),monetary_cents=("merchandise_cents","sum"))
    r["recency_days"]=(end-r["last"].dt.normalize()).dt.days
    r["as_of_date"]=end.strftime("%Y-%m-%d")
    for col,asc,score in [("recency_days",False,"r_score"),("frequency",True,"f_score"),("monetary_cents",True,"m_score")]:
        if r[col].nunique()<=1: r[score]=3
        else: r[score]=np.minimum(5,1+np.floor((r[col].rank(method="min",ascending=asc)-1)/(len(r)-1)*5)).astype(int)
    rules=[r.r_score.ge(4)&r.f_score.ge(4)&r.m_score.ge(4),r.f_score.ge(4)&r.r_score.ge(3),
           r.f_score.ge(4)&r.r_score.le(2),r.r_score.ge(4)&r.frequency.eq(1),r.r_score.le(2)&r.frequency.eq(1)]
    r["segment"]=np.select(rules,["Champions","Loyal","At risk repeat","Recent one-time","Dormant one-time"],default="Developing")
    results["v_customer_rfm"]=r.drop(columns="last")
    results["v_rfm_segments"]=r.groupby("segment",as_index=False).agg(
        customers=("customer_unique_id","size"),orders=("frequency","sum"),merchandise_cents=("monetary_cents","sum"),avg_recency_days=("recency_days","mean"))
    visits=d[d.purchase.lt(end)][["customer_unique_id","month_start"]].drop_duplicates()
    cohort=first[first.lt(end)].rename("first_month")
    freq=cohort.value_counts()
    visits=visits.join(cohort,on="customer_unique_id")
    visit_counts=visits.groupby(["first_month","month_start"]).size()
    cohort_rows=[]
    for initial,size in freq.items():
        for offset in range(24):
            activity=initial+pd.DateOffset(months=offset)
            observed=bool(activity<end)
            active=int(visit_counts.get((initial,activity),0)) if observed else np.nan
            cohort_rows.append(dict(first_month=initial.strftime("%Y-%m-%d"),offset_month=offset,activity_month=activity.strftime("%Y-%m-%d"),
                         cohort_size=size,complete_cohort=initial.strftime("%Y-%m-%d") in full_months,observed=observed,
                         comparable_activity_month=activity.strftime("%Y-%m-%d") in full_months,
                         active_customers=active,retention_rate=ratio(active,size)))
    results["v_cohort_retention"]=pd.DataFrame(cohort_rows)
    item=items[items.is_delivered].merge(products[["product_id","category_name"]],on="product_id",validate="many_to_one")
    cat=item.groupby("category_name",as_index=False).agg(items=("order_id","size"),delivered_orders=("order_id","nunique"),
                    merchandise_cents=("price_cents","sum"),freight_cents=("freight_value_cents","sum"))
    cat=cat.sort_values(["merchandise_cents","category_name"],ascending=[False,True],kind="stable").reset_index(drop=True)
    cat["sales_rank"]=np.arange(1,len(cat)+1); total=cat.merchandise_cents.sum()
    cat["sales_share"]=ratio(cat.merchandise_cents,total); cat["cumulative_sales_share"]=ratio(cat.merchandise_cents.cumsum(),total)
    results["v_category_performance"]=cat
    results["v_product_performance"]=item.groupby(["product_id","category_name"],as_index=False).agg(
        items=("order_id","size"),delivered_orders=("order_id","nunique"),merchandise_cents=("price_cents","sum"))
    region=d.groupby("customer_state",as_index=False).agg(delivered_orders=("order_id","size"),purchasing_customers=("customer_unique_id","nunique"),
        merchandise_cents=("merchandise_cents","sum"),on_time_eligible_orders=("on_time","count"),on_time_orders=("on_time",ntrue))
    region["on_time_rate"]=ratio(region.on_time_orders,region.on_time_eligible_orders)
    results["v_region_performance"]=region
    d["delivery_group"]=np.where(d.on_time.eq(True),"On time",np.where(d.on_time.eq(False),"Late","Unknown delivery"))
    d["low_reviews"]=d.review_score.le(2)
    dl=d.groupby("delivery_group",as_index=False).agg(delivered_orders=("order_id","size"),duration_eligible_orders=("delivery_days","count"),
        avg_delivery_days=("delivery_days","mean"),reviewed_orders=("review_score","count"),avg_review_score=("review_score","mean"),low_reviews=("low_reviews","sum"))
    dl["low_review_rate"]=ratio(dl.low_reviews,dl.reviewed_orders)
    results["v_delivery_satisfaction"]=dl
    pairs=d[d.on_time.notna()&d.review_score.notna()].dropna(subset=["late_days"])
    results["v_review_delay_correlation"]=pd.DataFrame([{"paired_orders":len(pairs),"pearson_r":pairs.late_days.corr(pairs.review_score)}])
    pay=payments[payments.is_delivered].groupby("payment_type",as_index=False).agg(payment_rows=("order_id","size"),
        orders_using_method=("order_id","nunique"),payment_cents=("payment_value_cents","sum"))
    pay["tender_share"]=ratio(pay.payment_cents,pay.payment_cents.sum())
    results["v_payment_mix"]=pay
    statuses=order.groupby("order_status",as_index=False).size().rename(columns={"size":"orders"})
    statuses["order_share"]=ratio(statuses.orders,statuses.orders.sum())
    results["v_order_status"]=statuses
    return results

KEYS={"v_executive":[],"v_monthly_sales":["month_start"],"v_annual_sales":["year"],"v_customer_rfm":["customer_unique_id"],
 "v_rfm_segments":["segment"],"v_cohort_retention":["first_month","offset_month"],"v_category_performance":["sales_rank"],
 "v_product_performance":["product_id"],"v_region_performance":["customer_state"],"v_delivery_satisfaction":["delivery_group"],
 "v_review_delay_correlation":[],"v_payment_mix":["payment_type"],"v_order_status":["order_status"]}

APPROX={"aov_cents","repeat_rate","cancellation_rate","on_time_rate","avg_delivery_days","avg_review_score","mom_growth",
 "yoy_growth","moving_avg_3m_cents","avg_recency_days","retention_rate","sales_share","cumulative_sales_share","low_review_rate","pearson_r","tender_share","order_share"}

def validate(results,out):
    report={}
    for name,expected in results.items():
        actual=pd.read_csv(out/(name+".csv"),low_memory=False)
        keys=KEYS[name]
        if set(actual)!=set(expected):raise AssertionError(f"{name}: column mismatch {set(actual)^set(expected)}")
        if keys:
            if actual.duplicated(keys).any() or expected.duplicated(keys).any(): raise AssertionError(f"{name}: duplicate keys")
            actual=actual.sort_values(keys).reset_index(drop=True); expected=expected.sort_values(keys).reset_index(drop=True)
        if len(actual)!=len(expected):raise AssertionError(f"{name}: row count differs")
        mismatches=[]
        for col in actual:
            a=actual[col]; b=expected[col]
            if pd.api.types.is_bool_dtype(b):
                # PostgreSQL COPY writes t/f.
                a=a.map(lambda x: {"t":True,"true":True,"1":True,"f":False,"false":False,"0":False}.get(str(x).lower(),np.nan))
            if col in APPROX: ok=np.isclose(a.astype(float),b.astype(float),atol=1e-7,rtol=1e-10,equal_nan=True)
            else: ok=(a.eq(b)|(a.isna()&b.isna())).fillna(False).to_numpy()
            if not np.all(ok):
                ix=np.flatnonzero(~ok)[:3]
                mismatches.append({"column":col,"mismatches":int((~ok).sum()),"examples":[[str(a.iloc[j]),str(b.iloc[j])] for j in ix]})
        report[name]={"rows":len(actual),"columns":len(actual.columns),"cells_compared":len(actual)*len(actual.columns),
                      "status":"PASS" if not mismatches else "FAIL","mismatches":mismatches}
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--processed",type=Path,default=ROOT/"data/processed")
    p.add_argument("--out",type=Path,default=ROOT/"reports/generated/analytics")
    a=p.parse_args(); result=validate(calculate(a.processed),a.out)
    report={"status":"PASS" if all(v["status"]=="PASS" for v in result.values()) else "FAIL",
            "views":result,"total_cells_compared":sum(v["cells_compared"] for v in result.values()),
            "tolerance":"currency cents/counts/keys/labels exact; derived ratios/means rtol 1e-10, atol 1e-7; nulls match only nulls"}
    (a.out/"python_reconciliation.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))
    if report["status"]!="PASS":raise SystemExit(1)
if __name__=="__main__":main()
