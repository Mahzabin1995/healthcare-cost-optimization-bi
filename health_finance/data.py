"""Generate fictional monthly department-level financial and operational records."""
import numpy as np
import pandas as pd

UNITS=("emergency","general","icu","surgery")
KEYS=["hospital","department","month"]
COSTS=["labor_cost","procurement_cost","facility_cost"]


def generate(seed=42,hospitals=6,months=72):
    if type(seed) is not int or not 0<=seed<2**32 or type(hospitals) is not int or not 2<=hospitals<=50 or type(months) is not int or not 36<=months<=240:
        raise ValueError("invalid seed, hospital count or month count")
    rng=np.random.default_rng(seed)
    financial=[]; staffing=[]; procurement=[]; flow=[]
    for h in range(hospitals):
        scale=rng.uniform(.8,1.25)
        for u,(volume,rate,basebed,consumption) in zip(UNITS,[(420,29,48,3),(240,32,45,4),(80,46,25,8),(180,38,32,6)]):
            carry=0.
            for m in range(months):
                key={"hospital":f"fictional-{h+1:02d}","department":u,"month":m}
                season=1+.13*np.sin(2*np.pi*(m-1)/12)+.05*np.cos(2*np.pi*m/6)
                carry=.55*carry+rng.normal(0,.045)
                mean=max(1,volume*scale*(1+.003*m)*(season+carry))
                cases=int(rng.poisson(mean))
                # Synthetic activity/capacity proxy, not actual patient-level LOS or clinical needs.
                stay={"emergency":1.2,"general":3.2,"icu":4.5,"surgery":2.6}[u]
                requested_days=int(round(cases*stay*max(.6,rng.normal(1,.07))))
                capacity=basebed*30
                utilized=min(capacity,requested_days)
                overflow=max(0,requested_days-capacity)
                work_needed=max(0,int(round(cases*(2.4+stay*.85)+rng.normal(0,20))))
                reg=min(work_needed,int(round(volume*scale*(2.4+stay*.85)*1.03)))
                overtime=max(0,work_needed-reg)
                wage=rate*(1+.002*m)
                labor=reg*wage+overtime*wage*1.5
                used=max(0,int(round(cases*consumption+rng.normal(0,10))))
                acquired=used+max(0,int(round(used*rng.uniform(.01,.09))))
                unit_price=(8+consumption*2.5)*(1+.0025*m)
                purchase=acquired*unit_price
                facility=basebed*520*(1+.002*m)+overflow*85+max(0,rng.normal(1800,240))
                revenue=cases*({'emergency':210,'general':390,'icu':720,'surgery':560}[u])*(1+.0015*m)
                financial.append({**key,"labor_cost":round(labor,2),"procurement_cost":round(purchase,2),
                                  "facility_cost":round(facility,2),"revenue":round(revenue,2)})
                staffing.append({**key,"regular_hours":reg,"overtime_hours":overtime,
                                 "work_hours":work_needed,"hourly_rate":round(wage,4)})
                procurement.append({**key,"items_used":used,"items_purchased":acquired,
                                    "unit_price":round(unit_price,4)})
                flow.append({**key,"cases":cases,"requested_bed_days":requested_days,"bed_day_capacity":capacity,
                             "occupied_bed_days":utilized,"overflow_bed_days":overflow})
    return {"financial":pd.DataFrame(financial),"staffing":pd.DataFrame(staffing),
            "procurement":pd.DataFrame(procurement),"flow":pd.DataFrame(flow)}


REQUIRED={
    "financial":COSTS+["revenue"],
    "staffing":["regular_hours","overtime_hours","work_hours","hourly_rate"],
    "procurement":["items_used","items_purchased","unit_price"],
    "flow":["cases","requested_bed_days","bed_day_capacity","occupied_bed_days","overflow_bed_days"]}


def consolidate(tables):
    if set(tables)!=set(REQUIRED):
        raise ValueError("exactly four source tables required")
    for name,cols in REQUIRED.items():
        frame=tables[name]
        if not set(KEYS+cols).issubset(frame.columns) or frame.empty or frame[KEYS].isna().any().any() or frame.duplicated(KEYS).any():
            raise ValueError(f"invalid or duplicate keys / fields: {name}")
        if (frame.month<0).any() or not np.equal(frame.month,np.floor(frame.month)).all():
            raise ValueError("invalid month")
        vals=frame[cols].to_numpy(dtype=float)
        if not np.isfinite(vals).all() or (vals<0).any():
            raise ValueError(f"nonfinite or negative data: {name}")
    f=tables["financial"][KEYS+REQUIRED["financial"]].copy()
    for name in ("staffing","procurement","flow"):
        f=f.merge(tables[name][KEYS+REQUIRED[name]],on=KEYS,how="outer",validate="one_to_one",indicator=True)
        if (f["_merge"]!="both").any():
            raise ValueError(f"unmatched source keys: {name}")
        f=f.drop(columns="_merge")
    if (f.regular_hours+f.overtime_hours!=f.work_hours).any() or (f.items_purchased<f.items_used).any():
        raise ValueError("operational balance failed")
    if (f.occupied_bed_days>f.bed_day_capacity).any() or (f.occupied_bed_days+f.overflow_bed_days!=f.requested_bed_days).any():
        raise ValueError("bed-day balance failed")
    f["total_cost"]=f[COSTS].sum(axis=1)
    f["operating_margin_amount"]=f.revenue-f.total_cost
    return f.sort_values(KEYS).reset_index(drop=True)


def kpis(frame):
    """Aggregate numerator/denominator, not mean of ratios."""
    cases=float(frame.cases.sum()); rev=float(frame.revenue.sum())
    cost=float(frame.total_cost.sum()); cap=float(frame.bed_day_capacity.sum())
    work=float(frame.work_hours.sum()); purchases=float(frame.items_purchased.sum())
    return {"cost":cost,"revenue":rev,"cases":int(cases),"cost_per_case":cost/cases if cases else None,
            "margin_pct":100*(rev-cost)/rev if rev else None,
            "overtime_share":float(frame.overtime_hours.sum())/work if work else None,
            "procurement_excess_share":float((frame.items_purchased-frame.items_used).sum())/purchases if purchases else None,
            "bed_utilization":float(frame.occupied_bed_days.sum())/cap if cap else None,
            "overflow_bed_days":int(frame.overflow_bed_days.sum())}
