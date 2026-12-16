"""One-month-ahead rolling-origin regression on synthetic department panels."""
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, root_mean_squared_error

IDS=["hospital","department"]
NUM=["month","next_month_sin","next_month_cos","cost_now","cost_lag1","cost_mean3","cost_year_ago",
     "cases_now","cases_lag1","cases_mean3","cases_year_ago","overtime_now","procurement_now","overflow_now"]
TARGETS={"cost":"target_cost","cases":"target_cases"}


def windows(panel):
    rows=[]
    for identity,g in panel.groupby(IDS,sort=True):
        g=g.sort_values("month").reset_index(drop=True)
        if g.month.duplicated().any() or not (g.month.diff().dropna()==1).all():
            raise ValueError("noncontiguous panel")
        for i in range(12,len(g)-1):
            r=g.iloc[i]; target=g.iloc[i+1]; tm=int(target.month)
            row=dict(zip(IDS,identity))
            row.update({"month":int(r.month),"target_month":tm,"next_month_sin":np.sin(2*np.pi*tm/12),
                        "next_month_cos":np.cos(2*np.pi*tm/12),"cost_now":r.total_cost,
                        "cost_lag1":g.iloc[i-1].total_cost,"cost_mean3":g.total_cost.iloc[i-2:i+1].mean(),
                        "cost_year_ago":g.iloc[i-11].total_cost,
                        "cases_now":r.cases,"cases_lag1":g.iloc[i-1].cases,
                        "cases_mean3":g.cases.iloc[i-2:i+1].mean(),
                        "cases_year_ago":g.iloc[i-11].cases,"overtime_now":r.overtime_hours,
                        "procurement_now":r.procurement_cost,"overflow_now":r.overflow_bed_days,
                        "target_cost":target.total_cost,"target_cases":target.cases})
            rows.append(row)
    if not rows:
        raise ValueError("no complete feature windows")
    return pd.DataFrame(rows)


def split(frame,months):
    if months<36 or frame.empty or not (frame.target_month==frame.month+1).all():
        raise ValueError("invalid one-step dates")
    a,b=int(months*2/3),int(months*5/6)
    parts={"train":frame[frame.target_month<a].copy(),
           "validation":frame[(frame.target_month>=a)&(frame.target_month<b)].copy(),
           "test":frame[frame.target_month>=b].copy()}
    if any(v.empty for v in parts.values()):
        raise ValueError("empty time split")
    return parts


def metrics(y,p):
    y=np.asarray(y,dtype=float); p=np.asarray(p,dtype=float)
    if y.shape!=p.shape or y.size==0 or not np.isfinite(y).all() or not np.isfinite(p).all() or (y<0).any():
        raise ValueError("invalid prediction inputs")
    den=np.abs(y).sum()
    return {"n":int(y.size),"mae":float(mean_absolute_error(y,p)),
            "rmse":float(root_mean_squared_error(y,p)),
            "wape_pct":float(100*np.abs(y-p).sum()/den) if den>0 else None}


def model(kind,seed):
    prep=ColumnTransformer([("numeric",StandardScaler(),NUM),
                            ("ids",OneHotEncoder(handle_unknown="ignore",sparse_output=False),IDS)])
    if kind=="ridge":
        reg=Ridge(alpha=10)
    elif kind=="forest":
        reg=RandomForestRegressor(n_estimators=100,min_samples_leaf=5,random_state=seed,n_jobs=1)
    else:
        raise ValueError("unknown model")
    return make_pipeline(prep,reg)


def evaluate(frame,months,seed=42):
    parts=split(frame,months)
    train=parts["train"]
    result={"status":"synthetic_only","feature_columns":IDS+NUM,
            "splits":{k:{"rows":len(v),"first_target_month":int(v.target_month.min()),
                          "last_target_month":int(v.target_month.max())} for k,v in parts.items()},
            "targets":{}}
    output=[]
    for label,col in TARGETS.items():
        fits={name:model(name,seed).fit(train[IDS+NUM],train[col]) for name in ("ridge","forest")}
        all_scores={}
        for name,p in parts.items():
            if name=="train": continue
            preds={"persistence":p[f"{label}_now"].to_numpy(),
                   "seasonal_naive":p[f"{label}_year_ago"].to_numpy()}
            preds.update({k:np.maximum(0,v.predict(p[IDS+NUM])) for k,v in fits.items()})
            all_scores[name]={k:metrics(p[col],v) for k,v in preds.items()}
            for k,v in preds.items():
                output.append(pd.DataFrame({"split":name,"target":label,"model":k,
                    "hospital":p.hospital,"department":p.department,"target_month":p.target_month,
                    "actual":p[col],"prediction":v}))
        selected=min(sorted(all_scores["validation"]),key=lambda k:all_scores["validation"][k]["mae"])
        result["targets"][label]={"metrics":all_scores,"selected_by_validation_mae":selected,
                                  "selected_test_metrics":all_scores["test"][selected]}
    return result,pd.concat(output,ignore_index=True)
