"""Break test (b), 2026-12-07: fake random-walk data run through COPIES of the frozen band code (pipeline/frozen/band is never touched).
Usage (repo root): python tools/breaktest_b_randomwalk.py [n_sims]  -> prints JSON. Results are logged in BREAKLOG.md. Not financial advice."""
import os, sys, shutil, tempfile, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N = int(sys.argv[1]) if len(sys.argv) > 1 else 100
T = tempfile.mkdtemp(prefix="breaktest_b_")
for f in ("lib.py", "charts.py", "bandlib.py"): shutil.copy(os.path.join(ROOT, "pipeline/frozen/band", f), T)
os.makedirs(os.path.join(T, "cache")); shutil.copy(os.path.join(ROOT, "pipeline/cache/coinmetrics.json"), os.path.join(T, "cache"))
CODE = r'''
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, json, lib, bandlib
N=%d
real=bandlib.P.loc[:"2026-10-24"].copy(); lr=np.diff(np.log(real.values)); idx=real.index
S0=bandlib.S[:]
def synth(kind,rng):
    if kind=="gbm_zero_drift":      # iid normal, vol follows the real series' rolling vol (shuffled in time), zero drift
        sd=pd.Series(lr).rolling(90,min_periods=30).std().bfill().values; sd=rng.permutation(sd); x=rng.normal(0,1,len(lr))*sd
    elif kind=="shuffled_returns":  # real daily returns in random order (keeps size distribution and drift, kills cycles)
        x=rng.permutation(lr)
    else:                           # iid bootstrap with drift removed
        x=rng.choice(lr,len(lr))-lr.mean()
    p=real.iloc[0]*np.exp(np.concatenate([[0],np.cumsum(x)])); return pd.Series(p,index=idx)
def evaluate(P):
    bandlib.P=P; bandlib.S=[P.index[0]]+S0[1:]; res=[]
    for h in bandlib.lib.HALVINGS[1:]:
        end=min(h+pd.Timedelta(days=900),pd.Timestamp("2026-10-24"))
        try: B,info=bandlib.band(h,end,model="damp")
        except Exception as e: return dict(error=repr(e))
        if len(B)==0: res.append(dict(empty=True)); continue
        Bp=10**B; act=P.loc[h:end]; ad=act.idxmax(); pk=Bp.md.idxmax()
        res.append(dict(inside=bool(Bp.lo[ad]<=act[ad]<=Bp.hi[ad]),timing=abs((ad-pk).days),ratio=float(act[ad]/Bp.md[pk]),rho=float(info["rho"]),finite=bool(np.isfinite(Bp.values).all())))
    return res
# reality first
base=evaluate(real.copy()); out={"real":base}
for kind in ("gbm_zero_drift","shuffled_returns","bootstrap_no_drift"):
    rng=np.random.default_rng(7); ins=[];tim=[];rat=[];rho=[];err=0;nf=0;allin=0;empt=0
    for s in range(N):
        r=evaluate(synth(kind,rng))
        if isinstance(r,dict): err+=1; continue
        res=[x for x in r if not x.get("empty")]; empt+=len(r)-len(res); r=res
        ins+= [x["inside"] for x in r]; tim+=[x["timing"] for x in r]; rat+=[x["ratio"] for x in r]; rho+=[x["rho"] for x in r]; nf+=sum(not x["finite"] for x in r); allin+=all(x["inside"] for x in r)
    out[kind]=dict(sims=N,errors=err,empty_bands=empt,nonfinite=nf,top_inside_band=round(float(np.mean(ins)),3),all3_inside=round(allin/max(N-err,1),3),
        median_timing_err_days=float(np.median(tim)),share_timing_within_30d=round(float(np.mean(np.array(tim)<=30)),3),
        top_vs_mid_ratio_p10_p50_p90=[round(float(np.percentile(rat,q)),2) for q in (10,50,90)],rho_p10_p50_p90=[round(float(np.percentile(rho,q)),3) for q in (10,50,90)])
print(json.dumps(out,indent=1,default=float))
''' % N
open(os.path.join(T, "run.py"), "w").write(CODE)
sys.exit(subprocess.call([sys.executable, "run.py"], cwd=T, env={**os.environ, "OFFLINE": "1", "PYTHONDONTWRITEBYTECODE": "1"}))
