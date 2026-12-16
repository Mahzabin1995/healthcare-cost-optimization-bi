"""Run offline synthetic financial forecasting, constrained scenarios and BI exports."""
import argparse
import json
import platform
from pathlib import Path
import numpy as np
import pandas as pd
import scipy
import sklearn
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from . import __version__,data,forecast,optimization,scenario,evidence

ROOT=Path(__file__).resolve().parents[1]


def plots(out,panel,pred,result,opt):
    total=panel.groupby("month")[data.COSTS].sum()
    fig,ax=plt.subplots(figsize=(10,4))
    total.plot.area(ax=ax,color=["#0e7490","#64748b","#c2410c"])
    ax.set(xlabel="Synthetic month",ylabel="Fictional currency units",title="Synthetic portfolio cost by category")
    fig.tight_layout();fig.savefig(out/"cost_trends.png",dpi=160);plt.close(fig)
    selected=result["targets"]["cost"]["selected_by_validation_mae"]
    p=pred[(pred.split=="test")&(pred.target=="cost")&(pred.model==selected)].groupby("target_month")[["actual","prediction"]].sum()
    fig,ax=plt.subplots(figsize=(8,4))
    p.plot(ax=ax,marker="o",color=["#334155","#0e7490"])
    ax.set(xlabel="Held-out target month",ylabel="Fictional currency units",title="Synthetic total cost forecast — validation-selected model")
    fig.tight_layout();fig.savefig(out/"cost_forecast.png",dpi=160);plt.close(fig)
    test=result["targets"]["cost"]["metrics"]["test"]
    fig,ax=plt.subplots(figsize=(8,4))
    ax.bar(list(test),[v["mae"] for v in test.values()],color="#0e7490")
    ax.set(ylabel="MAE (fictional currency)",title="Synthetic test cost forecast comparison")
    ax.tick_params(axis="x",labelrotation=15);fig.tight_layout();fig.savefig(out/"forecast_comparison.png",dpi=160);plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,4))
    pos=np.arange(2); names=["workforce","flow_capacity"]
    ax.bar(pos-.18,[opt[k]["illustrative_feasible_comparison_cost"] for k in names],.36,label="Feasible illustrative baseline",color="#94a3b8")
    ax.bar(pos+.18,[opt[k]["total_cost"] for k in names],.36,label="Constrained solution",color="#0e7490")
    ax.set(xticks=pos,xticklabels=["Workforce blocks","Capacity blocks"],ylabel="Fictional currency",title="Separate hypothetical allocation objectives")
    ax.set_ylim(0,ax.get_ylim()[1]*1.2);ax.legend(loc="upper right");fig.tight_layout();fig.savefig(out/"optimization_scenarios.png",dpi=160);plt.close(fig)


def run(output,config=None):
    cfg=config if config is not None else json.loads((ROOT/"config/demo.json").read_text())
    if not isinstance(cfg,dict) or set(cfg)!={"seed","hospitals","months"}:raise ValueError("invalid config")
    out=Path(output);out.mkdir(parents=True,exist_ok=True)
    if any(out.iterdir()):raise FileExistsError("output folder must be empty")
    tables=data.generate(**cfg); panel=data.consolidate(tables)
    result,pred=forecast.evaluate(forecast.windows(panel),cfg["months"],cfg["seed"])
    # Latest held-out forecast for one fictional hospital, only estimated demand used for illustrative allocation.
    selected=result["targets"]["cases"]["selected_by_validation_mae"]
    p=pred[(pred.split=="test")&(pred.target=="cases")&(pred.model==selected)]
    hospital=sorted(p.hospital.unique())[0]; month=int(p.target_month.max())
    rows=p[(p.hospital==hospital)&(p.target_month==month)].set_index("department").reindex(data.UNITS)
    opt=optimization.scenarios(rows.prediction.to_numpy())
    opt["context"]={"hospital":hospital,"target_month":month,"demand_model":selected,
                    "department_order":list(data.UNITS),"case_predictions":list(map(float,rows.prediction))}
    kpis=[]
    for (h,u,m),g in panel.groupby(data.KEYS,sort=True):
        kpis.append({"hospital":h,"department":u,"month":int(m),**data.kpis(g)})
    for k,t in tables.items():t.to_csv(out/f"synthetic_{k}.csv",index=False)
    panel.to_csv(out/"bi_monthly_panel.csv",index=False)
    pd.DataFrame(kpis).to_csv(out/"bi_monthly_kpis.csv",index=False)
    pred.to_csv(out/"forecast_predictions.csv",index=False)
    allocations=[]
    for key in ("workforce","flow_capacity"):
        allocations.extend({"scenario":key,"department":data.UNITS[r["slot"]],**r} for r in opt[key]["plan"])
    pd.DataFrame(allocations).to_csv(out/"allocation_plan.csv",index=False)
    pd.DataFrame(evidence.read_claims()).to_csv(out/"paper_claims_separate.csv",index=False)
    report={"status":"synthetic_research_companion_not_paper_replication",
            "manifest":{"version":__version__,"python":platform.python_version(),"numpy":np.__version__,
                         "pandas":pd.__version__,"scipy":scipy.__version__,"scikit_learn":sklearn.__version__,
                         "matplotlib":matplotlib.__version__,"config":cfg},
            "source_rows":{k:len(t) for k,t in tables.items()},"panel_rows":len(panel),
            "portfolio_kpis":data.kpis(panel),"forecast":result,"optimization":opt,
            "cost_benefit_hypothetical":scenario.sensitivity(),
            "paper_evidence":{"rows":len(evidence.read_claims()),"status":"paper_reported_not_revalidated"}}
    plots(out,panel,pred,result,opt)
    (out/"report.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--synthetic",required=True,action="store_true")
    p.add_argument("--config",type=Path)
    p.add_argument("--output",default="runs/demo")
    args=p.parse_args()
    r=run(args.output,json.loads(args.config.read_text()) if args.config else None)
    print(f"Complete: {r['panel_rows']} synthetic hospital-department-month rows; {args.output}/report.json")


if __name__=="__main__":
    main()
