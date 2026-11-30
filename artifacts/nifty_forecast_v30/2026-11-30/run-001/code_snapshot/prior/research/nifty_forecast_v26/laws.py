from .common import *
from research.nifty_forecast_v25.laws import Law,score,sign_projection,mix
def store(name,laws):
    p=(OUT/name).resolve();assert p.is_relative_to(OUT.resolve());p.parent.mkdir(parents=True,exist_ok=True)
    lengths=np.array([len(v.atoms) for v in laws],np.int64)
    np.savez_compressed(p,atoms=np.concatenate([v.atoms for v in laws]),weights=np.concatenate([v.weights for v in laws]),offsets=np.r_[0,np.cumsum(lengths)])
def load(name,root=OUT):
    with np.load(root/name) as z:return tuple(z[k] for k in ['atoms','weights','offsets'])
def piece(book,i):
    a,w,o=book;return Law(a[o[i]:o[i+1]],w[o[i]:o[i+1]])
