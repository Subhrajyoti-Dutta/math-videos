"""Generate and validate the immutable, resolution-independent math dataset.

One NPZ contains arrays plus a manifest, written atomically. No pickle.
Rendering workers read a completed bundle; they do not generate or mutate it.
"""
import argparse
from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path
import os
import tempfile

import numpy as np
from mpmath import mp

from pipeline.project import ROOT, project_dir, read_yaml
from pipeline.render import output_lock
from shared.mathematics.number_theory import primes_up_to, prime_power_events, ulam_coordinates
from shared.mathematics.distributions import prime_counts, chebyshev_values, step_vertices, logarithmic_integral, schoenfeld_bound
from shared.mathematics.complex_analysis import zeta_path, partial_sum_path, continued_zeta
from shared.mathematics.explicit_formula import zero_table, reconstruct, baseline, normalized_gaps, gue_example


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def array_digest(a):
    a = np.ascontiguousarray(a)
    return sha256(a.dtype.str.encode()+str(a.shape).encode()+a.tobytes()).hexdigest()


def configuration(root):
    settings = read_yaml(root/"data/computation.yaml")
    if settings["kind"] != "riemann_v1":
        raise ValueError("Unsupported math dataset kind")
    limits = {"prime_limit": (100, 10_000_000), "prime_samples": (10, 10000),
              "spiral_side": (3, 301), "zero_count": (3, 200), "zero_digits": (25, 100),
              "reconstruction_max": (8, 200), "reconstruction_samples": (100, 20000),
              "path_samples": (10, 1000), "path_digits": (25, 100)}
    for k,(lo,hi) in limits.items():
        v = settings[k]
        if type(v) is not int or not lo <= v <= hi:
            raise ValueError(f"Invalid math data setting: {k}")
    if settings["spiral_side"] % 2 != 1 or settings["prime_limit"] < settings["spiral_side"]**2 or settings["prime_limit"] < settings["reconstruction_max"]:
        raise ValueError("Prime limit must cover spiral and reconstruction, spiral side must be odd")
    ks = settings["truncations"]
    if not isinstance(ks,list) or not ks or any(type(k) is not int for k in ks) or ks != sorted(set(ks)) or ks[0]!=0 or ks[-1]!=settings["zero_count"]:
        raise ValueError("Invalid truncation counts")
    code = [*sorted((ROOT/"shared/mathematics").glob("*.py")), Path(__file__)]
    identity = {"schema": 1, "settings": settings, "numpy": version("numpy"), "mpmath": version("mpmath"),
                "code": {str(f.relative_to(ROOT)): digest(f) for f in code}}
    key = sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()
    return settings, identity, key


def generate_arrays(s):
    primes = np.asarray(primes_up_to(s["prime_limit"]), dtype=np.int64)
    events = np.asarray(prime_power_events(s["reconstruction_max"]), dtype=np.int64)
    x = np.unique(np.concatenate((np.linspace(2, s["reconstruction_max"], s["reconstruction_samples"]),
                                  events[:,0].astype(float))))
    zero_strings = np.asarray(zero_table(s["zero_count"], digits=s["zero_digits"]))
    zeros = np.asarray([complex(float(b),float(g)) for b,g in zero_strings])
    waves, approximation = reconstruct(x, zeros, s["truncations"])
    px = np.unique(np.concatenate((np.geomspace(2, s["prime_limit"], s["prime_samples"]),
                                   [10,100,s["prime_limit"]], [1000] if s["prime_limit"]>=1000 else [])))
    li = logarithmic_integral(px)
    pi = prime_counts(px, primes)
    n = s["spiral_side"]**2
    paths = np.asarray([2+1j*np.linspace(0,12,s["path_samples"]),
                        np.linspace(1.25,2.75,s["path_samples"])+3j,
                        np.linspace(.25,2,s["path_samples"])+5j,
                        .5+1j*np.linspace(12,26,s["path_samples"])])
    outputs = np.asarray([zeta_path(row,digits=s["path_digits"]) for row in paths])
    terms_input = np.asarray([2+1j*t for t in (0, np.pi/(2*np.log(2)), 3, 6)])
    return {"primes": primes, "spiral_xy": np.asarray(ulam_coordinates(n), dtype=np.int64),
            "spiral_prime": np.isin(np.arange(1,n+1),primes),
            "prime_x": px, "prime_pi": pi, "li": li, "li_from_two": li-float(mp.li(2)),
            "prime_residual": pi-li, "prime_trend": px/np.log(px),
            "prime_power_events": events, "reconstruction_x": x,
            "psi": chebyshev_values(x,events), "psi0": chebyshev_values(x,events,midpoint=True),
            "psi_vertices": step_vertices([(int(q),float(np.log(p))) for q,p,k in events],start=2,end=s["reconstruction_max"]),
            "zero_decimal": zero_strings, "zeros": zeros, "pair_waves": waves,
            "baseline": baseline(x), "truncations": np.asarray(s["truncations"],dtype=np.int64),
            "reconstruction": approximation, "reconstruction_error": approximation-chebyshev_values(x,events,midpoint=True),
            "zeta_inputs": paths, "zeta_outputs": outputs, "term_inputs": terms_input,
            "partial_sum_paths": np.asarray([partial_sum_path(z,256) for z in terms_input]),
            "partial_sum_targets": np.asarray([continued_zeta(z) for z in terms_input]),
            "zero_gaps": normalized_gaps(zeros), "gue_example_gaps": gue_example()}


def validate_arrays(a,s):
    # Independent factorization of small integers, not the generating prime-power routine.
    from shared.mathematics.number_theory import prime_factors
    def require(ok,message):
        if not ok:
            raise ValueError(message)
    for k,v in a.items():
        if v.dtype.kind in "fci":
            require(np.isfinite(v).all(),f"Nonfinite array {k}")
    primes=a["primes"]
    require(np.array_equal(primes,np.asarray(primes_up_to(s["prime_limit"]))),"Prime sieve mismatch")
    for n,want in ((10,4),(100,25),(1000,168),(1000000,78498)):
        if n<=s["prime_limit"]:
            require(np.searchsorted(primes,n,side="right")==want,f"π({n}) mismatch")
    x=a["reconstruction_x"]
    require(np.all(np.diff(x)>0) and x[0]==2 and x[-1]==s["reconstruction_max"],"Reconstruction domain mismatch")
    expected=[]
    cumulative=0.
    for n in range(2,s["reconstruction_max"]+1):
        f=prime_factors(n)
        w=float(np.log(f[0])) if len(set(f))==1 else 0.
        if w:
            expected.append((n,f[0],len(f)))
        j=np.searchsorted(x,n)
        if w:
            require(j<len(x) and x[j]==n,"Missing jump sample")
            require(abs(a["psi0"][j]-(cumulative+w/2))<1e-10,"Incorrect midpoint")
            require(abs(a["psi"][j]-(cumulative+w))<1e-10,"Incorrect right-continuous value")
        cumulative+=w
    require(np.array_equal(a["prime_power_events"],expected),"Prime-power event mismatch")
    require(np.array_equal(a["truncations"],s["truncations"]),"Truncations mismatch")
    require(a["pair_waves"].shape==(s["zero_count"],len(x)),"Wave shape mismatch")
    require(a["reconstruction"].shape==(len(s["truncations"]),len(x)),"Reconstruction shape mismatch")
    require(np.allclose(a["reconstruction"][0],a["baseline"],rtol=0,atol=1e-12),"Baseline mismatch")
    require(np.allclose(a["reconstruction_error"],a["reconstruction"]-a["psi0"],rtol=0,atol=1e-12),"Error array mismatch")
    with mp.workdps(s["zero_digits"]+10):
        zeros=[mp.mpc(str(b),str(g)) for b,g in a["zero_decimal"]]
        require(len(zeros)==s["zero_count"] and all(z.real==mp.mpf(".5") for z in zeros),"Zero coordinates mismatch")
        require(all(a.imag<b.imag for a,b in zip(zeros,zeros[1:])),"Zero ordering mismatch")
        require(np.array_equal(a["zeros"],np.asarray([complex(z) for z in zeros])),"Float zero table mismatch")
        for z in zeros:
            require(abs(mp.zeta(z))<mp.power(10,-(s["zero_digits"]-8)),"Zero residual too large")
        # Independent high-precision direct complex sum (both conjugates).
        for j in (0,len(x)//2,len(x)-1,int(np.searchsorted(x,8.))):
            v=mp.mpf(float(x[j]))
            base=v-mp.log(2*mp.pi)-mp.log(1-v**(-2))/2
            for i,k in enumerate(s["truncations"]):
                direct=base-mp.fsum(v**z/z+v**z.conjugate()/z.conjugate() for z in zeros[:k])
                require(abs(float(direct.real)-a["reconstruction"][i,j])<1e-9,"Explicit formula mismatch")
        for i in range(len(a["zeta_inputs"])):
            for j in (0,s["path_samples"]//2,s["path_samples"]-1):
                require(abs(complex(mp.zeta(complex(a["zeta_inputs"][i,j])))-a["zeta_outputs"][i,j])<1e-10,"Zeta mapping mismatch")
    require(np.array_equal(a["spiral_prime"],np.isin(np.arange(1,s["spiral_side"]**2+1),primes)),"Spiral primes mismatch")
    require(len(set(map(tuple,a["spiral_xy"])))==s["spiral_side"]**2,"Spiral coordinates duplicated")
    require(np.all(np.abs(np.diff(a["spiral_xy"],axis=0)).sum(axis=1)==1),"Spiral not contiguous")
    require(np.allclose(a["prime_residual"],a["prime_pi"]-a["li"],rtol=0,atol=1e-12),"Prime residual mismatch")
    if s["prime_limit"]==1000000:
        require(abs(a["li"][-1]-78627.54915946218)<1e-7,"Conventional li mismatch")
        require(abs(float(schoenfeld_bound(1000000))-549.70169915957)<1e-7,"Bound mismatch")


def load_bundle(root, *, validate=False):
    s,identity,key=configuration(root)
    path=root/"data/generated"/f"{key}.npz"
    if not path.is_file():
        raise ValueError("Math dataset missing or stale; run python -m pipeline.math_data VIDEO_ID --generate")
    with np.load(path,allow_pickle=False) as archive:
        manifest=json.loads(str(archive["manifest"].item()))
        arrays={k:archive[k] for k in archive.files if k!="manifest"}
    if manifest["key"]!=key or manifest["identity"]!=identity or manifest["arrays"]!={k:array_digest(v) for k,v in arrays.items()}:
        raise ValueError("Math dataset metadata or checksum mismatch")
    if validate:
        validate_arrays(arrays,s)
    for v in arrays.values():
        v.setflags(write=False)
    return arrays,manifest,path


def prepare(root, *, force=False):
    s,identity,key=configuration(root)
    folder=root/"data/generated"
    folder.mkdir(parents=True,exist_ok=True)
    path=folder/f"{key}.npz"
    with output_lock(folder):
        if path.exists() and not force:
            return load_bundle(root,validate=True)
        a=generate_arrays(s)
        validate_arrays(a,s)
        manifest={"key":key,"identity":identity,"arrays":{k:array_digest(v) for k,v in a.items()},
                  "source_ids":["B1","B3","B6","B7","B9","B13"],
                  "conventions":{"zeros":"positive-ordinate critical-line numerical zeros, not proof",
                                 "reconstruction":"finite conjugate-pair truncations, baseline includes constant and trivial-zero correction",
                                 "psi0":"midpoint at jumps; exact reference independently computed",
                                 "li":"conventional principal value, separate from-two array",
                                 "gue":"seeded illustration, not zeta fit"}}
        fd,tmp=tempfile.mkstemp(suffix=".npz",dir=folder)
        os.close(fd)
        try:
            np.savez_compressed(tmp,manifest=np.asarray(json.dumps(manifest,sort_keys=True)),**a)
            os.replace(tmp,path)
        finally:
            Path(tmp).unlink(missing_ok=True)
    return load_bundle(root,validate=False)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--generate",action="store_true")
    group.add_argument("--validate",action="store_true")
    parser.add_argument("--force",action="store_true",help="Recompute even if the cached dataset exists")
    args=parser.parse_args()
    if args.force and not args.generate:
        parser.error("--force requires --generate")
    root=project_dir(args.video_id)
    a,m,path=prepare(root,force=args.force) if args.generate else load_bundle(root,validate=True)
    print(f"Math data PASS: {len(a['primes'])} primes, {len(a['zeros'])} numerical zero pairs, {len(a['reconstruction_x'])} reconstruction samples")
    print(f"Truncations: {a['truncations'].tolist()}; {len(a)} arrays; SHA256 cache identity {m['key']}")
    print(f"Local dataset: {path}")
    print("Finite numerical checks, not a proof or visual-quality certification.")


if __name__=="__main__":
    main()
