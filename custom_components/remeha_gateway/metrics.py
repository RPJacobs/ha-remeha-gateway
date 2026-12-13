"""Duration-weighted aggregation. Timestamp units are UTC seconds."""
from math import isfinite

def numeric(v):
    try:
        n=float(v)
        return n if isfinite(n) else None
    except (ValueError,TypeError):
        return None

def aggregate(rows,edges):
    import bisect
    def empty():
        return dict(sec=0,seen=0,on=0,cv=0,ww=0,starts=0,cycles=0,minutes=0,short=0,cvcycles=0,ret=0,diff=0,wt=0,gas=None)
    bins=[empty() for _ in edges[1:]]
    cur={}
    prev=edges[0]
    start=None
    heating=None
    gas=None
    def add(a,b):
        nonlocal start
        while a<b:
            i=bisect.bisect_right(edges,a)-1
            r=bins[i]
            stop=min(b,edges[i+1])
            dt=stop-a
            r['sec']+=dt
            if cur.get("flame") in ("on","off"):
                r["seen"]+=dt
            if cur.get("flame")=="on":
                r["on"]+=dt
                if cur.get("mode")=="3":
                    r["cv"]+=dt
                    flow=numeric(cur.get("flow"));ret=numeric(cur.get("ret"))
                    if flow is not None and ret is not None and -30<=ret<=120 and -30<=flow<=120:
                        r["ret"]+=ret*dt;r["diff"]+=(flow-ret)*dt;r["wt"]+=dt
                elif cur.get("mode")=="4":r["ww"]+=dt
            a=stop
    for ts,key,value in sorted(rows,key=lambda x:(x[0],x[1]!="mode")):
        if ts>=edges[-1]:break
        if ts<edges[0]:
            cur[key]=value
            if key=="gas" and numeric(value) is not None:gas=float(value)
            continue
        add(prev,ts);prev=ts
        r=bins[bisect.bisect_right(edges,ts)-1]
        if key=="gas":
            n=numeric(value)
            if n is not None:
                if gas is not None and n>=gas:
                    r["gas"]=(r["gas"] or 0)+n-gas
                gas=n
        if key=="flame":
            old=cur.get(key)
            if old=="off" and value=="on":
                start=ts;heating=None;r["starts"]+=1
                if cur.get("mode") in ("3","4"):heating=cur["mode"]
            elif old=="on" and value=="off" and start is not None:
                r["cycles"]+=1;r["minutes"]+=(ts-start)/60
                if heating=="3":
                    r["cvcycles"]+=1
                    if ts-start<180:r["short"]+=1
                start=None
            elif value not in ("on","off"):start=None
        if key=="mode" and start is not None and value in ("3","4"):
            if value=="4" or heating is None:heating=value
        cur[key]=value
    add(prev,edges[-1])
    def finish(r):
        seen=r['seen'];wt=r['wt']
        return dict(starts=r['starts'] if seen else None,on=round(r['on']/3600,3) if seen else None,
            cv=round(r['cv']/3600,3) if seen else None,ww=round(r['ww']/3600,3) if seen else None,
            avg=round(r['minutes']/r['cycles'],2) if r['cycles'] else None,
            short=r['short'] if seen else None,cycles=r['cvcycles'] if seen else None,
            ret=round(r['ret']/wt,2) if wt else None,diff=round(r['diff']/wt,2) if wt else None,
            cover=round(100*seen/r['sec'],1) if r['sec'] and seen else None,
            gas=round(r['gas'],3) if r['gas'] is not None else None)
    allbins={k:sum(r[k] or 0 for r in bins) for k in bins[0]}
    if all(r["gas"] is None for r in bins):allbins["gas"]=None
    return finish(allbins),[finish(x) for x in bins]
