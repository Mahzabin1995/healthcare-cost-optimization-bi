"""Constrained, fictional allocation problems; no actual staffing or care decisions."""
import math
import numpy as np
from scipy.optimize import Bounds,LinearConstraint,milp


def _integer(v,name,lo=0,hi=1000000):
    if type(v) is not int or not lo<=v<=hi: raise ValueError(f"invalid {name}")
    return v


def _positive(v,name):
    if not isinstance(v,(int,float)) or not math.isfinite(v) or v<0: raise ValueError(f"invalid {name}")
    return float(v)


def _solve(cost,lower,upper,rows,lb,ub):
    arr=np.asarray(rows,dtype=float); c=np.asarray(cost,dtype=float)
    result=milp(c,integrality=np.ones(len(c)),bounds=Bounds(lower,upper),
                constraints=LinearConstraint(arr,lb,ub),options={"time_limit":30})
    if not result.success or result.x is None:
        raise ValueError("no verified optimal allocation: "+str(result.message))
    x=np.rint(result.x).astype(int)
    if not np.allclose(x,result.x,atol=1e-5) or (x<np.array(lower)-1e-6).any() or (x>np.array(upper)+1e-6).any() or (arr@x<np.array(lb)-1e-6).any() or (arr@x>np.array(ub)+1e-6).any():
        raise RuntimeError("post-solve constraint verification failed")
    return x,float(c@x)


def allocate_capacity(demands,base_caps,overtime_caps,external_caps,regular_budget,
                      regular_price,overtime_price,external_price,min_regular=None):
    """Integer generic service blocks, every fictional request covered, no slack."""
    n=len(demands)
    if n<1 or not all(len(x)==n for x in (base_caps,overtime_caps,external_caps)):
        raise ValueError("inconsistent capacity arrays")
    min_regular=[0]*n if min_regular is None else list(min_regular)
    if len(min_regular)!=n: raise ValueError("inconsistent lower bounds")
    for name,vec in (("demand",demands),("base",base_caps),("overtime",overtime_caps),("external",external_caps),("min_regular",min_regular)):
        for v in vec:_integer(v,name)
    _integer(regular_budget,"regular_budget")
    if any(a>b for a,b in zip(min_regular,base_caps)): raise ValueError("regular minimum above cap")
    prices=[_positive(x,"unit price") for x in (regular_price,overtime_price,external_price)]
    if not prices[0]<=prices[1]<=prices[2]: raise ValueError("expected nondecreasing capacity rates")
    cost=np.array(prices*n)
    lo=[]; upper=[]; rows=[]; lb=[]; ub=[]
    for i in range(n):
        lo.extend([min_regular[i],0,0]);upper.extend([base_caps[i],overtime_caps[i],external_caps[i]])
        row=np.zeros(n*3); row[i*3:i*3+3]=1
        rows.append(row);lb.append(demands[i]);ub.append(demands[i])
    row=np.zeros(n*3);row[::3]=1
    rows.append(row);lb.append(0);ub.append(regular_budget)
    x,obj=_solve(cost,lo,upper,rows,lb,ub)
    plan=[{"slot":i,"required":demands[i],"regular":int(x[3*i]),
           "supplemental":int(x[3*i+1]),"external":int(x[3*i+2])} for i in range(n)]
    return {"status":"synthetic_constraints_only","total_cost":obj,"plan":plan,
            "regular_used":int(x[::3].sum()),"unmet_units":0}


def procurement(demand,stock,suppliers,holding_price=.5):
    """Choose integer packs and supplier activation, satisfying a fictional requirement."""
    _integer(demand,"demand");_integer(stock,"stock")
    holding_price=_positive(holding_price,"holding rate")
    if not suppliers: raise ValueError("suppliers required")
    n=len(suppliers); prices=[]; lo=[]; up=[]; rows=[]; lb=[]; ub=[]
    packs=[]; names=set()
    for i,s in enumerate(suppliers):
        if set(s)!={"name","pack","max_packs","price_per_pack","fixed_fee","eligible"} or not isinstance(s["name"],str) or not s["name"] or s["name"] in names or type(s["eligible"]) is not bool:
            raise ValueError("invalid supplier")
        names.add(s["name"])
        pack=_integer(s["pack"],"pack",1); cap=_integer(s["max_packs"],"max packs") if s["eligible"] else 0
        price=_positive(s["price_per_pack"],"pack price");fee=_positive(s["fixed_fee"],"fee")
        packs.append(pack);prices.extend([round(price+pack*holding_price,10),fee])
        lo.extend([0,0]);up.extend([cap,int(cap>0)])
        # x <= cap*y and y <= x; no activation without a purchase.
        row=np.zeros(2*n);row[2*i]=1;row[2*i+1]=-cap
        rows.append(row);lb.append(-np.inf);ub.append(0)
        row=np.zeros(2*n);row[2*i]=-1;row[2*i+1]=1
        rows.append(row);lb.append(-np.inf);ub.append(0)
    r=np.zeros(2*n);r[::2]=packs
    rows.append(r);lb.append(max(0,demand-stock));ub.append(np.inf)
    x,_=_solve(prices,lo,up,rows,lb,ub)
    bought=sum(int(x[2*i])*packs[i] for i in range(n))
    remaining=stock+bought-demand
    cost=sum(int(x[2*i])*suppliers[i]["price_per_pack"]+int(x[2*i+1])*suppliers[i]["fixed_fee"] for i in range(n))
    return {"status":"synthetic_constraints_only","demand":demand,"initial_stock":stock,"bought_units":bought,
            "ending_stock":remaining,"unmet_units":0,"purchase_cost":float(cost),
            "holding_cost":float(remaining*holding_price),"total_cost":float(cost+remaining*holding_price),
            "orders":[{"supplier":s["name"],"packs":int(x[2*i])} for i,s in enumerate(suppliers)]}


def scenarios(case_predictions):
    """Use forecasts only as fictional demand proxies. No clinical thresholds."""
    p=np.asarray(case_predictions,dtype=float)
    if p.shape!=(4,) or not np.isfinite(p).all() or (p<0).any():raise ValueError("four finite demand predictions required")
    blocks=[max(1,int(math.ceil(v/10))) for v in p]
    work=[d+max(1,d//3) for d in blocks]
    workforce=allocate_capacity(work,work,[max(1,d//2) for d in work],work,
                                int(sum(work)*.8),30,45,65,[max(0,d//3) for d in work])
    flow=allocate_capacity(blocks,blocks,[max(1,d//2) for d in blocks],blocks,
                           int(sum(blocks)*.85),20,40,70,[0]*4)
    suppliers=[{"name":"fictional-A","pack":12,"max_packs":150,"price_per_pack":95,"fixed_fee":40,"eligible":True},
               {"name":"fictional-B","pack":10,"max_packs":130,"price_per_pack":83,"fixed_fee":20,"eligible":True},
               {"name":"fictional-C","pack":8,"max_packs":100,"price_per_pack":65,"fixed_fee":5,"eligible":False}]
    # One fictional consumable category with explicit fixed stock; cap within demo scope.
    demand=max(1,int(math.ceil(p.sum()/2)))
    procurement_result=procurement(demand,20,suppliers)
    # Feasible comparison: all demands covered at the highest rate; must honor regular minimum.
    baseline_work=sum((max(0,d//3)*30+(d-max(0,d//3))*65) for d in work)
    baseline_flow=sum(blocks)*70
    return {"workforce":{**workforce,"illustrative_feasible_comparison_cost":baseline_work},
            "flow_capacity":{**flow,"illustrative_feasible_comparison_cost":baseline_flow},
            "procurement":procurement_result}
