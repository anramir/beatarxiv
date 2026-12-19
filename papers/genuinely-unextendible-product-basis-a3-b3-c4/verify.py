#!/usr/bin/env python3
"""Verify genuinely unextendible orthogonal product states in C^3 x C^3 x C^4."""
import argparse
import json
from itertools import combinations, permutations
from pathlib import Path
import sys

MAX_BYTES=32768
BASELINE=23
MAXIMIZE=False
DIMS=(3,3,4)
P=1_000_000_007
ZERO=(0,0)
ONE=(1,0)

def mul(x,y):
    a,b=x
    c,d=y
    return a*c-b*d,a*d+b*c

def dot(a,b):
    # Complex bilinear form; conjugate first argument separately for Hermitian tests.
    x=y=0
    for l,r in zip(a,b):
        u,v=mul(l,r)
        x+=u
        y+=v
    return x,y

def determinant(rows,d):
    x=y=0
    for order,sgn in PERMS[d]:
        p=ONE
        for i,j in enumerate(order):
            p=mul(p,rows[i][j])
        x+=sgn*p[0]
        y+=sgn*p[1]
    return x,y

PERMS={d:[(p,(-1)**sum(p[i]>p[j] for i in range(d) for j in range(i+1,d)))
          for p in permutations(range(d))] for d in (2,3)}

def normal(rows,d):
    cofactor=[]
    for j in range(d):
        a,b=determinant([row[:j]+row[j+1:] for row in rows],d-1)
        cofactor.append((a,b) if j%2==0 else (-a,-b))
    return cofactor

def full_rank(rows,d):
    # Certify complex rank d via the 2d real columns. A nonzero minor
    # modulo a prime is a sufficient exact certificate over the integers.
    if len(rows)<d:
        return False
    basis={}
    for row in rows:
        re=[a for a,b in row]
        im=[b for a,b in row]
        for signed in (re+[-b for b in im],im+re):
            v=[c%P for c in signed]
            for j,x in enumerate(v):
                if x==0:
                    continue
                if j not in basis:
                    inv=pow(x,-1,P)
                    basis[j]=[(c*inv)%P for c in v[j:]]
                    if len(basis)==2*d:
                        return True
                    break
                for k,c in enumerate(basis[j],j):
                    v[k]=(v[k]-x*c)%P
    return False

def element(x):
    if type(x) is int:
        vals=(x,0)
    elif isinstance(x,list) and len(x)==2:
        vals=tuple(x)
    else:
        raise ValueError("coordinate must be integer or Gaussian integer [real,imag]")
    if any(type(t) is not int or abs(t)>10**6 for t in vals):
        raise ValueError("coordinates must be bounded integers")
    return vals

def score(doc):
    states=doc.get("states")
    if set(doc)!={"states"} or not isinstance(states,list) or not 16<=len(states)<=23:
        raise ValueError("expected 16 to 23 states")
    parsed=[]
    for row in states:
        if not isinstance(row,list) or len(row)!=3:
            raise ValueError("each state must have three factors")
        fs=[]
        for vector,d in zip(row,DIMS):
            if not isinstance(vector,list) or len(vector)!=d:
                raise ValueError("factor has wrong dimension")
            v=[element(c) for c in vector]
            if not any(c!=ZERO for c in v):
                raise ValueError("zero tensor factor")
            fs.append(v)
        parsed.append(fs)
    for i,j in combinations(range(len(parsed)),2):
        if not any(dot([(a,-b) for a,b in x],y)==ZERO for x,y in zip(parsed[i],parsed[j])):
            raise ValueError(f"states {i} and {j} are not orthogonal")
    for cut,d in enumerate(DIMS):
        u,v=[j for j in range(3) if j!=cut]
        dim=DIMS[u]*DIMS[v]
        local=[row[cut] for row in parsed]
        rest=[[mul(a,b) for a in row[u] for b in row[v]] for row in parsed]
        if not full_rank(local,d):
            raise ValueError(f"cut {cut}: could not certify full local span")
        seen=set()
        # If a nonzero vector is orthogonal to some local factors, their span
        # is proper. Extend their span to a hyperplane using other local rows.
        # If the complementary tensor rows span, no nonzero partner can exist.
        for generators in combinations(local,d-1):
            h=normal(generators,d)
            if not any(c!=ZERO for c in h):
                continue
            mask=sum(1<<k for k,r in enumerate(local) if dot(r,h)==ZERO)
            if mask in seen:
                continue
            seen.add(mask)
            if not full_rank([r for k,r in enumerate(rest) if not ((mask>>k)&1)],dim):
                raise ValueError(f"cut {cut}: could not certify complementary span (mask {mask})")
    return len(states)

def controls(doc):
    states=doc["states"]
    yield {"states":states[:-1]}
    yield {"states":[states[1]]+states[1:]}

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
