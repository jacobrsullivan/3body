"""Single entry point to the catalogues, with data tiers and sealing (PROTOCOL.md section 4).

    from rfi import catalog
    recs = catalog.load("liliao_large", "roadmap_case2")

Tiers:
  dev        free use
  validation used to choose among candidates; every use is logged in results/registry.csv
  lockbox    stability information is SEALED: the loader strips every stability field from
             `given` unless the environment variable RFI_UNSEAL_LOCKBOX is set to the opening
             token written in the logbook at the time of an authorised opening.
Masses, starting states and periods of lock-box records are not sealed.
"""
from __future__ import annotations

import importlib.util
import os
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]

TIERS = {
    ("benchmarks", "*"): "dev",
    ("liliao_large", "roadmap_case1"): "dev",
    ("liliao_large", "roadmap_case2"): "dev",
    ("liliao_large", "nonhier135445"): "lockbox",
    ("liliao_large", "spatial10059"): "lockbox",
    ("liliao_large", "pianotrio"): "lockbox",
    ("liliao_planar", "equal695"): "dev",
    ("liliao_planar", "freefall316"): "dev",
    ("liliao_planar", "unequal1349"): "lockbox",
    ("hristov", "sym4860_euler"): "dev",
    ("hristov", "sym4860_free"): "dev",
    ("hristov", "fig8sat821"): "dev",
    ("hristov", "chor164_nontriv"): "dev",
    ("hristov", "chor164_triv259"): "dev",
    ("hristov", "chor462"): "dev",
    ("hristov", "new123"): "dev",
    ("hristov", "stab971"): "validation",
    ("hristov", "euler12431"): "validation",
    ("hristov", "euler_add332"): "validation",
    ("hristov", "euler421562"): "validation",
    ("hristov", "euler_stable8"): "validation",
    ("hristov", "euler_free35"): "validation",
    ("hristov", "free24582"): "lockbox",
    ("hristov", "free_selfdual236"): "lockbox",
}

_STABILITY_KEYS = ("stab", "eigen", "multiplier", "linearly", "angle", "lyap", "classification",
                   "max_abs", "ln_max", "winding", "exponent")


def tier(source: str, subset: str) -> str:
    return TIERS.get((source, subset)) or TIERS.get((source, "*")) or "unassigned"


def _module(source: str):
    path = ROOT / "data" / source / ("generators.py" if source == "benchmarks" else "loader.py")
    spec = importlib.util.spec_from_file_location(f"rfi_data_{source}", path)
    mod = importlib.util.module_from_spec(spec)
    import sys
    if str(path.parent) not in sys.path:
        sys.path.append(str(path.parent))   # some data modules import siblings lazily
    spec.loader.exec_module(mod)
    return mod


def load(source: str, subset: str | None = None):
    """Records of one subset, sealed according to its tier."""
    mod = _module(source)
    recs = mod.load(subset) if subset is not None else mod.load()
    t = tier(source, subset or "*")
    if t == "unassigned":
        raise ValueError(f"{source}/{subset} has no tier; add it to rfi.catalog.TIERS first")
    if t == "lockbox" and not os.environ.get("RFI_UNSEAL_LOCKBOX"):
        for r in recs:
            g = r.get("given") or {}
            r["given"] = {k: v for k, v in g.items() if not any(s in k.lower() for s in _STABILITY_KEYS)}
            d = r.get("derived") or {}
            if d:
                r["derived"] = {k: v for k, v in d.items() if not any(s in k.lower() for s in _STABILITY_KEYS)}
            r["sealed"] = True
    for r in recs:
        r["tier"] = t
    return recs


def load_aux(source: str, name: str, **kwargs):
    """Tier-checked access to auxiliary tables of a source.
    Supported: ("liliao_large", "roadmap_classification", case=1|2), development tier."""
    if (source, name) == ("liliao_large", "roadmap_classification"):
        case = int(kwargs["case"])
        if tier(source, f"roadmap_case{case}") != "dev":
            raise ValueError("auxiliary table not in the development tier")
        return _module(source).load_roadmap_classification(case)
    raise ValueError(f"no auxiliary table {source}/{name}")
