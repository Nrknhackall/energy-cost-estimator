"""Estimate an energy bill from local tiered tariffs."""
from __future__ import annotations
import argparse
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import json
from pathlib import Path

def dec(value,label,allow_zero=True):
    try: n=Decimal(str(value))
    except (InvalidOperation,ValueError) as exc: raise ValueError(f"{label} must be numeric") from exc
    if not n.is_finite() or n < 0 or (not allow_zero and n==0): raise ValueError(f"{label} must be finite and {'non-negative' if allow_zero else 'positive'}")
    return n

def estimate(usage_kwh, tiers: list[dict], fixed_charge=0) -> dict:
    usage=dec(usage_kwh,"usage_kwh"); fixed=dec(fixed_charge,"fixed_charge")
    if not isinstance(tiers,list) or not tiers: raise ValueError("tiers must be a non-empty list")
    upper=[]; rates=[]; previous=Decimal(0)
    for index,tier in enumerate(tiers):
        limit=tier.get("up_to_kwh")
        bound=None if limit is None else dec(limit,f"tier {index+1} limit",allow_zero=False)
        rate=dec(tier.get("rate"),f"tier {index+1} rate")
        if bound is not None:
            if bound<=previous: raise ValueError("tier limits must be strictly increasing")
            previous=bound
        elif index!=len(tiers)-1: raise ValueError("unlimited tier must be last")
        upper.append(bound); rates.append(rate)
    if upper[-1] is not None: raise ValueError("last tier must have up_to_kwh null")
    remaining=usage; lower=Decimal(0); energy=Decimal(0); breakdown=[]
    for bound,rate in zip(upper,rates):
        quantity=remaining if bound is None else min(remaining,bound-lower)
        energy+=quantity*rate; breakdown.append({"kwh":format(quantity,"f"),"rate":format(rate,"f"),"cost":format(quantity*rate,"f")})
        remaining-=quantity
        if bound is not None: lower=bound
    total=energy+fixed
    return {"usage_kwh":format(usage,"f"),"energy_charge":format(energy.quantize(Decimal("0.01"),rounding=ROUND_HALF_UP),"f"),"fixed_charge":format(fixed.quantize(Decimal("0.01"),rounding=ROUND_HALF_UP),"f"),"estimated_total":format(total.quantize(Decimal("0.01"),rounding=ROUND_HALF_UP),"f"),"tiers":breakdown}

def main():
    parser=argparse.ArgumentParser(description="Estimate a bill from a local tiered electricity tariff JSON file.")
    parser.add_argument("tariff",type=Path); parser.add_argument("usage_kwh",type=Decimal); args=parser.parse_args()
    try:
        data=json.loads(args.tariff.read_text(encoding="utf-8")); result=estimate(args.usage_kwh,data["tiers"],data.get("fixed_charge",0))
    except (OSError,UnicodeError,json.JSONDecodeError,KeyError,TypeError,ValueError) as exc:
        print(json.dumps({"ok":False,"error":str(exc)})); return 2
    print(json.dumps({"ok":True,**result},indent=2)); return 0

if __name__=="__main__": raise SystemExit(main())
