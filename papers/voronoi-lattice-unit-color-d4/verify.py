#!/usr/bin/env python3
"""Replay a finite BeatArXiv witness with exact arithmetic."""
import argparse
import itertools
import json
from pathlib import Path
import sys

MAX_BYTES=65536
BASELINE=43
MAXIMIZE=False
from math import gcd, isqrt, prod

def dot(a,b):
    return sum(x*y for x,y in zip(a,b))

def cofactor(A):
    return [[((-1)**(i+j))*det([r[:j]+r[j+1:] for l,r in enumerate(A) if l!=i])
             for j in range(len(A))] for i in range(len(A))]

def det(A):
    if len(A)==1:
        return A[0][0]
    if len(A)==2:
        return A[0][0]*A[1][1]-A[0][1]*A[1][0]
    if len(A)==3:
        a,b,c=A
        return a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0])
    return sum((-1)**j*a*det([r[:j]+r[j+1:] for r in A[1:]]) for j,a in enumerate(A[0]))

def mul(Q,v):
    return tuple(dot(r,v) for r in Q)

def form(Q,v):
    return dot(v,mul(Q,v))

def solve_num(A,b):
    C=cofactor(A)
    d=dot(A[0],C[0])
    if d==0:
        return None
    sign=1 if d>0 else -1
    return tuple(sign*sum(C[i][j]*b[i] for i in range(4)) for j in range(4)),abs(d)

def vector(x,cap):
    return isinstance(x,list) and len(x)==4 and all(type(i) is int and abs(i)<=cap for i in x)

def vertices(Q,vectors):
    H=[]
    for v in vectors:
        a=tuple(2*i for i in mul(Q,v))
        k=form(Q,v)
        H.extend(((a,k),(tuple(-i for i in a),k)))
    # With opposite pairs, four independent normals imply boundedness.
    if not any(det(A) for A in itertools.combinations([a for a,b in H[::2]],4)):
        raise ValueError("outer-cell normals do not span")
    out=set()
    for part in itertools.combinations(H,4):
        A,b=zip(*part)
        sol=solve_num(A,b)
        if sol is None:
            continue
        y,d=sol
        if all(dot(a,y)<=k*d for a,k in H):
            g=gcd(d,*y)
            out.add((tuple(z//g for z in y),d//g))
    if not out:
        raise ValueError("no outer vertices")
    return out

def score(doc):
    if set(doc)!={"gram","basis","vectors","directions"}:
        raise ValueError("expected gram, basis, vectors and directions")
    Q,T,V,rows=(doc[k] for k in ("gram","basis","vectors","directions"))
    if not all(isinstance(M,list) and len(M)==4 and all(vector(row,10**9) for row in M) for M in (Q,T)):
        raise ValueError("Gram and basis must be bounded 4x4 integer matrices")
    if Q!=[list(row) for row in zip(*Q)] or any(det([r[:k] for r in Q[:k]])<=0 for k in range(1,5)):
        raise ValueError("Gram matrix must be symmetric positive definite")
    index=abs(det(T))
    if not 1<=index<=43:
        raise ValueError("positive index at most 43 required")
    if not isinstance(V,list) or not 4<=len(V)<=15 or any(not vector(v,32) or not any(v) for v in V):
        raise ValueError("four to fifteen bounded nonzero test vectors required")
    if not isinstance(rows,list) or len(rows)>128:
        raise ValueError("too many supporting directions")
    directions={}
    for row in rows:
        if not isinstance(row,list) or len(row)!=2 or not vector(row[0],32) or not vector(row[1],10**12) or not all(map(any,row)):
            raise ValueError("invalid supporting direction")
        w,n=row
        s=next(z for z in w if z)<0
        if s:
            w,n=[-z for z in w],[-z for z in n]
        if tuple(w) in directions:
            raise ValueError("duplicate support certificate")
        directions[tuple(w)]=mul(Q,n),form(Q,n)
    vert=vertices(Q,V)
    # 4*max norm^2 is the diameter squared of this centrally symmetric outer polytope.
    dn,dd=0,1
    for v,d in vert:
        n=4*form(Q,v)
        if n*dd>dn*d*d:
            dn,dd=n,d*d
    g=gcd(dn,dd)
    dn,dd=dn//g,dd//g
    C=cofactor(Q)
    dq=det(Q)
    # Exact Cauchy–Schwarz bounds in coordinates for all translations of squared norm <= 4*diam^2.
    B=[isqrt((4*dn*C[i][i])//(dd*dq)) for i in range(4)]
    if max(B)>16 or prod(2*b+1 for b in B)>200000:
        raise ValueError("inconclusive: exact translation window exceeds certificate cap")
    adjrows=cofactor(T)
    for w in itertools.product(*(range(-b,b+1) for b in B)):
        first=next((z for z in w if z),0)
        if first<=0 or any(dot(z,w)%index for z in adjrows) or form(Q,w)*dd>4*dn:
            continue
        if w not in directions:
            raise ValueError(f"missing support for translation {w}")
        Qn,nn=directions[w]
        sn,sd=0,1
        for v,d in vert:
            a=dot(Qn,v)
            if a*sd>sn*d:
                sn,sd=a,d
        gap=dot(Qn,w)*sd-2*sn
        if gap<=0 or gap*gap*dd<=sd*sd*nn*dn:
            raise ValueError(f"strict separation not certified for translation {w}")
    return index

def controls(doc):
    yield dict(doc,basis=[[int(i==j) for j in range(4)] for i in range(4)])
    yield dict(doc,directions=[])
    yield dict(doc,gram=[[0]*4 for _ in range(4)])


def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate JSON key")
        obj[key] = value
    return obj


def reject_constant(_):
    raise ValueError("non-finite JSON constant")


def read_witness(path):
    if not path.is_file() or path.stat().st_size > MAX_BYTES:
        raise ValueError("expected a regular JSON file within the byte cap")
    with path.open("rb") as source:
        data = source.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("file exceeds byte cap")
    obj = json.loads(data.decode("utf-8"), object_pairs_hook=unique_object,
                     parse_constant=reject_constant)
    if not isinstance(obj, dict):
        raise ValueError("expected a JSON object")
    return obj


def beats_baseline(value):
    return value > BASELINE if MAXIMIZE else value < BASELINE


def self_test():
    fixture = Path(__file__).resolve().parent / "data" / "baseline.json"
    witness = read_witness(fixture)
    value = score(witness)
    if value != BASELINE or beats_baseline(value):
        raise ValueError("baseline scored incorrectly")
    for candidate in controls(witness):
        try:
            score(candidate)
        except ValueError:
            continue
        raise ValueError("negative control accepted")
    print(f"OK: baseline {value}; negative controls rejected.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", nargs="?", type=Path)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--require-improvement", action="store_true")
    args = parser.parse_args()
    try:
        if args.self_test:
            return self_test()
        if args.candidate is None:
            parser.error("supply a candidate JSON file or --self-test")
        value = score(read_witness(args.candidate))
        if args.require_improvement and not beats_baseline(value):
            raise ValueError(f"valid witness ({value}) does not improve the pinned baseline")
        print(json.dumps({"verified": True, "metric_value": value}))
        return 0
    except (OSError, ValueError, RecursionError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
