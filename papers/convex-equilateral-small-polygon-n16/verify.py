#!/usr/bin/env python3
"""Certify the perimeter of a strictly convex equilateral small 16-gon."""
import argparse
import json
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import sys

MAX_BYTES = 65536
BASELINE = 3135287888
MAXIMIZE = True

def trim(p):
    while p and p[-1] == 0:
        p.pop()
    return p

def sub(a,b):
    r = a[:] + [0]*max(0,len(b)-len(a))
    for i,t in enumerate(b):
        r[i]-=t
    return trim(r)

def times(a,b):
    if not a or not b:
        return []
    r=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):
            r[i+j]+=x*y
    return trim(r)

def scale(a,b):
    return trim([x*b for x in a])

def divisible(a,b):
    # Pseudo-reduction uses integer coefficients. Each step multiplies a by
    # the nonzero leading coefficient of b before making cancellation exact.
    while a and len(a)>=len(b):
        a=sub(scale(a,b[-1]),[0]*(len(a)-len(b))+scale(b,a[-1]))
    return not a

def bounds(poly,l,r):
    lo=hi=Fraction(0)
    for c in reversed(poly):
        products=(lo*l,lo*r,hi*l,hi*r)
        lo,hi=min(products)+c,max(products)+c
    return lo,hi

def poly(p,max_degree):
    if not isinstance(p,list) or not 1<=len(p)<=max_degree+1 or any(type(x) is not int or abs(x)>10**12 for x in p):
        raise ValueError("polynomial outside coefficient or degree cap")
    return trim(p[:])

def rational(pair):
    if not isinstance(pair,list) or len(pair)!=2 or any(type(x) is not int or abs(x)>10**48 for x in pair) or pair[1]<=0:
        raise ValueError("expected a bounded integer numerator and positive denominator")
    return Fraction(*pair)

def score(doc):
    if set(doc)!={"root","bracket","denominator","points","score"}:
        raise ValueError("missing or unexpected certificate fields")
    f=poly(doc["root"],32)
    bracket=doc["bracket"]
    if not isinstance(bracket,list) or len(bracket)!=2:
        raise ValueError("expected a two-endpoint bracket")
    l,r=map(rational,bracket)
    if not -1<=l<r<=1 or len(f)<2 or bounds(f,l,l)[0]*bounds(f,r,r)[0]>=0:
        raise ValueError("root polynomial must change sign across the bracket")
    den=poly(doc["denominator"],16)
    if bounds(den,l,r)[0]<=0:
        raise ValueError("common coordinate denominator must be positive throughout the bracket")
    declared=doc["score"]
    if type(declared) is not int or not 0<=declared<=16*10**9:
        raise ValueError("invalid scaled perimeter score")
    xy=doc["points"]
    if not isinstance(xy,list) or len(xy)!=16:
        raise ValueError("polygon must have sixteen vertices")
    points=[]
    for p in xy:
        if not isinstance(p,list) or len(p)!=2:
            raise ValueError("each point must have two numerator polynomials")
        points.append(tuple(poly(c,16) for c in p))
    den2=times(den,den)

    def delta(i,j):
        return tuple(sub(b,a) for a,b in zip(points[i],points[j]))

    def sq(i,j):
        x,y=delta(i,j)
        return sub(times(x,x),scale(times(y,y),-1))

    def nonnegative(p):
        lo,hi=bounds(p,l,r)
        return lo>=0 or (hi>=0 and divisible(p,f))

    side=sq(0,1)
    if bounds(side,l,r)[0]<=0:
        raise ValueError("cannot certify a positive side length")
    for i in range(1,16):
        if not divisible(sub(sq(i,(i+1)%16),side),f):
            raise ValueError("sides are not certified equal")
    for i,j in combinations(range(16),2):
        if not nonnegative(sub(den2,sq(i,j))):
            raise ValueError(f"diameter not certified for vertices {i} and {j}")
    signs=set()
    for i in range(16):
        j=(i+1)%16
        a,b=delta(i,j)
        for k in range(16):
            if k in (i,j):
                continue
            u,v=delta(i,k)
            lo,hi=bounds(sub(times(a,v),times(b,u)),l,r)
            signs.add(1 if lo>0 else -1 if hi<0 else 0)
            if 0 in signs or len(signs)!=1:
                raise ValueError("strict convexity and boundary order not certified")
    # floor(1e9 * 16 * side_length); both comparisons are between nonnegative quantities.
    num=scale(side,(16*10**9)**2)
    if not nonnegative(sub(num,scale(den2,declared**2))) or bounds(sub(scale(den2,(declared+1)**2),num),l,r)[0]<=0:
        raise ValueError("declared score is not certified as the exact perimeter floor")
    return declared

def controls(doc):
    yield {**doc,"score":doc["score"]+1}
    yield {**doc,"root":[1,0,1]}
    yield {**doc,"points":[[[2*c for c in p] for p in xy] for xy in doc["points"]]}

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
