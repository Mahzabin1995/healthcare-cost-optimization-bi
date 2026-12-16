"""Hypothetical cost-benefit arithmetic, not observed savings or investment advice."""
import math


def cost_benefit(buckets,rates,setup,annual_operating,years):
    if not buckets or set(buckets)!=set(rates) or type(years) is not int or years<1:
        raise ValueError("inconsistent scenario")
    if any(not isinstance(v,(int,float)) or not math.isfinite(v) or v<0
           for v in [*buckets.values(),setup,annual_operating]):
        raise ValueError("invalid nonnegative costs")
    if any(not isinstance(v,(int,float)) or not math.isfinite(v) or not 0<=v<=1 for v in rates.values()):
        raise ValueError("invalid reduction fractions")
    avoided=sum(buckets[k]*rates[k] for k in buckets)
    net=avoided-annual_operating
    return {"status":"hypothetical_only","annual_avoided_cost":avoided,"annual_net":net,
            "setup":setup,"years":years,"undiscounted_net":years*net-setup,
            "simple_payback_years":setup/net if net>0 else None}


def sensitivity():
    bases={"labor":250000,"procurement":100000,"facility":150000}
    return {name:cost_benefit(bases,{k:r for k in bases},25000,12000,3)
            for name,r in (("low",.02),("middle",.05),("high",.08))}
