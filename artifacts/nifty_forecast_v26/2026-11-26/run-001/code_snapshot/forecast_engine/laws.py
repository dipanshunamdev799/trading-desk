"""Pure predecessor law mathematics, with V25-owned serialization only."""
from .common import *
from research.nifty_forecast_v24.laws import Law,mix,score,sign_projection
def store(name,laws):
    path=(OUT/name).resolve()
    if not path.is_relative_to(OUT.resolve()):raise ValueError('V25 writer escaped V25 output')
    path.parent.mkdir(parents=True,exist_ok=True)
    sizes=np.array([len(a.atoms) for a in laws],np.int64)
    np.savez_compressed(path,atoms=np.concatenate([a.atoms for a in laws]),weights=np.concatenate([a.weights for a in laws]),offsets=np.r_[0,np.cumsum(sizes)])
def load(name,root=OUT):
    with np.load(root/name,allow_pickle=False) as z:return tuple(z[k] for k in ['atoms','weights','offsets'])
def piece(book,i):
    a,w,o=book;return Law(a[o[i]:o[i+1]],w[o[i]:o[i+1]])
