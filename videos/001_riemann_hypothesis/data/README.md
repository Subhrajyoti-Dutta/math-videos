# Data

Track small verified source data and provenance; keep generated datasets in data/generated/.

## Mathematical datasets

Video 001 has a tracked `data/computation.yaml` defining the numerical plot inputs. Run:

```sh
python -m pipeline.math_data 001 --generate
python -m pipeline.validate_all 001 --stage math
```

The dataset is a compressed NPZ in ignored data/generated/, keyed by settings, numerical library versions and code hashes. It is generated under a lock, checked, and atomically published. It contains exact prime indices and jump locations, floating-point logarithmic weights, sampled prime trends/residuals, Ulam spiral coordinates, high-precision decimal zero coordinates, complex map paths, partial sum paths, real pair corrections and explicit-formula truncations. The exact weighted staircase is computed independently of the zero sum. The reconstruction domain is x=2…60 and default truncations are 0,1,5,20,50 conjugate pairs. Finite reconstruction is not an exact staircase or proof of RH. GUE comparison is a seeded illustrative sample. All values are resolution independent. Path samples are finite approximations, not a full analytic map; avoid pole crossings. Use `pipeline.math_data.load_bundle(root)` from future scene implementations after preparation, never generate inside render workers. The loader checks identity and every array hash, and returns read-only arrays. Reuse a single bundle for the opening, climax and finale. The validator uses independent arithmetic factorization, numerical residuals and high-precision complex sums at selected samples. Full human mathematical and visual review remains required. Existing narration and storyboard remain unchanged.

Mathematical references: B1, B3, B6, B7, B9, B13 in ../sources.yaml. See [mpmath zeta documentation](https://mpmath.org/doc/current/functions/zeta.html) for the numerical provider. Data are local and never committed.
