"""Exact verifier for unit-distance-chromatic-girth-order-g5-k4."""
from __future__ import annotations
import argparse
import itertools
import json
import sys
from pathlib import Path
from fractions import Fraction

PAPER_BASELINE = 43
DIRECTION = "minimize"
MAX_BYTES = 800_000

def strict_int(x):
    return type(x) is int

def no_duplicates(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError("duplicate JSON key")
        result[k] = v
    return result

def no_constant(_token):
    raise ValueError("non-finite JSON constant")

def load(path):
    if not path.is_file():
        raise ValueError("not a regular file")
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("witness is too large")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=no_duplicates, parse_constant=no_constant)

def beats(value):
    return value < PAPER_BASELINE if DIRECTION == "minimize" else value > PAPER_BASELINE

def self_test():
    base = load(Path(__file__).parent / "data" / "baseline.json")
    value = score(base)
    if value != PAPER_BASELINE or beats(value):
        raise ValueError("bad baseline score")
    for invalid in controls(base):
        try:
            score(invalid)
        except ValueError:
            continue
        raise ValueError("accepted negative control")
    print(f"OK: baseline score {value}; rejected negative controls")
    return 0

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path, nargs="?")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--require-improvement", action="store_true")
    args = parser.parse_args()
    try:
        if args.self_test:
            return self_test()
        if args.candidate is None:
            parser.error("provide a JSON witness or --self-test")
        value = score(load(args.candidate))
        if args.require_improvement and not beats(value):
            raise ValueError("valid witness is not a strict improvement")
    except (OSError, ValueError, RecursionError, OverflowError) as exc:
        print(f"ERROR: {str(exc)[:240]}", file=sys.stderr)
        return 1
    print(json.dumps({"verified": True, "metric_value": value}, separators=(",", ":")))
    return 0

def rat(x):
    if type(x) is not str or not 1 <= len(x) <= 80:
        raise ValueError("invalid rational literal")
    import re
    match = re.fullmatch(r"([+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+))(?:[eE]([+-]?[0-9]{1,2})|/([0-9]+))?", x)
    if not match or (match.group(3) and "." in match.group(1)):
        raise ValueError("use finite decimal or rational literals")
    try:
        f = Fraction(x)
    except (ZeroDivisionError, ValueError):
        raise ValueError("invalid rational literal") from None
    if f.numerator.bit_length() > 280 or f.denominator.bit_length() > 280:
        raise ValueError("rational exceeds size limit")
    return f

def score(doc):
    if type(doc) is not dict:
        raise ValueError("expected graph and rational isolation data")
    n=doc.get("n")
    if not strict_int(n) or not 4 <= n <= 43:
        raise ValueError("invalid n")
    edges=doc.get("edges")
    if type(edges) is not list or not 1 <= len(edges) <= n*(n-1)//2:
        raise ValueError("invalid edges")
    if any(type(e) is not list or len(e)!=2 or not all(strict_int(x) for x in e) or not 0 <= e[0] < e[1] < n for e in edges):
        raise ValueError("edges must be ordered index pairs")
    E=set(map(tuple,edges))
    if len(E)!=len(edges):
        raise ValueError("duplicate edge")
    anchor=doc.get("anchor")
    if type(anchor) is not list or len(anchor)!=2 or not all(strict_int(x) for x in anchor) or tuple(anchor) not in E:
        raise ValueError("anchors must be a named edge")
    a,b=anchor
    center=doc.get("center")
    if type(center) is not list or len(center)!=n or any(type(p) is not list or len(p)!=2 for p in center):
        raise ValueError("bad box center dimensions")
    C=[list(map(rat,p)) for p in center]
    if C[a]!=[0,0] or C[b]!=[1,0] or any(abs(x)>10000 for p in C for x in p):
        raise ValueError("bad anchor coordinates or excessive magnitude")
    r=rat(doc.get("radius"))
    if not 0 < r <= 1:
        raise ValueError("invalid radius")
    es=[tuple(e) for e in edges if e!=anchor]
    free={(v,t):i for i,(v,t) in enumerate((v,t) for v in range(n) if v not in anchor for t in range(2))}
    m=len(free)
    if len(es)!=m:
        raise ValueError("this certificate format needs a square anchored distance system")
    raw=doc.get("inverse_approx")
    if type(raw) is not list or len(raw)!=m or any(type(row) is not list or len(row)!=m for row in raw):
        raise ValueError("bad inverse matrix dimensions")
    col=doc.get("coloring4")
    if type(col) is not list or len(col)!=n or any(not strict_int(x) or not 0 <= x < 4 for x in col) or any(col[u]==col[v] for u,v in E):
        raise ValueError("not a proper four-coloring")
    adj=[set() for _ in range(n)]
    for u,v in E:
        adj[u].add(v);adj[v].add(u)
    girth=n+1
    for v in range(n):
        ds=[-1]*n; par=[-1]*n; queue=[v]; ds[v]=0
        for u in queue:
            for w in adj[u]:
                if ds[w]<0:
                    ds[w]=ds[u]+1; par[w]=u; queue.append(w)
                elif par[u]!=w and par[w]!=u:
                    girth=min(girth,ds[u]+ds[w]+1)
    if girth!=5:
        raise ValueError("girth is not five")
    # Compute the exact contraction inequality using the sparse edge Jacobian.
    B=[list(map(rat,row)) for row in raw]
    denominators={x.denominator for row in B for x in row}
    # A huge product of unrelated denominators can itself be a denial of service.
    # This certificate format uses finite decimals (powers of 2 and 5) or a bounded common denominator.
    import math
    for terms in (denominators,{x.denominator for p in C for x in p}|{r.denominator}):
        lcm=1
        for den in terms:
            lcm=math.lcm(lcm,den)
            if lcm.bit_length()>512:
                raise ValueError("rational common-denominator cap exceeded")
    F=[]; J=[]; W=[]
    for u,v in es:
        z=[C[u][t]-C[v][t] for t in range(2)]
        F.append(sum(x*x for x in z)-1)
        J.append({free[(i,t)]:2*z[t]*sign for i,sign in ((u,1),(v,-1)) for t in range(2) if (i,t) in free})
        q=sum((i,0) in free for i in (u,v))
        W.append(4*q*q*r)
    for i,row in enumerate(B):
        residual=[Fraction(j==i) for j in range(m)]
        for w,jrow in zip(row,J):
            if w:
                for k,x in jrow.items():
                    residual[k]-=w*x
        contraction=sum(map(abs,residual))+sum(abs(w)*x for w,x in zip(row,W))
        shift=abs(sum(w*f for w,f in zip(row,F)))
        if contraction>=1 or shift+contraction*r>=r:
            raise ValueError("no contraction certificate for the coordinate box")
    for u,v in itertools.combinations(range(n),2):
        delta=r*sum((i,0) in free for i in (u,v))
        z=[abs(C[u][t]-C[v][t]) for t in range(2)]
        lo=sum(max(0,x-delta)**2 for x in z)
        hi=sum((x+delta)**2 for x in z)
        if lo<=0 or ((u,v) not in E and lo<=1<=hi):
            raise ValueError("coincident vertices or potential extra unit edge")
    # A proper 4-coloring is checked above; bounded exact backtracking rules out 3.
    colors=[-1]*n;colors[a]=0;colors[b]=1
    nodes=0
    def three():
        nonlocal nodes
        nodes+=1
        if nodes>250000:
            raise ValueError("three-color replay exceeds its node budget")
        chosen=-1; key=(-1,-1); unavailable=set()
        for v in range(n):
            if colors[v]>=0:
                continue
            used={colors[w] for w in adj[v] if colors[w]>=0}
            if len(used)==3:
                return False
            tie=(len(used),len(adj[v]))
            if tie>key:
                chosen,key,unavailable=v,tie,used
        if chosen<0:
            return True
        for color in range(3):
            if color not in unavailable:
                colors[chosen]=color
                if three():
                    return True
        colors[chosen]=-1
        return False
    if three():
        raise ValueError("graph is three-colorable")
    return n

def controls(base):
    x=dict(base)
    x["coloring4"]=[0]*base["n"]
    y=dict(base)
    y["inverse_approx"]=[["0"]*len(row) for row in base["inverse_approx"]]
    return [x,y]


if __name__ == "__main__":
    raise SystemExit(main())
