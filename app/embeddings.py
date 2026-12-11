
import numpy as np, re, hashlib
DIM = 256
def _tok(s): return re.findall(r"[a-z0-9]+", s.lower())
def _seed(tok): return int.from_bytes(hashlib.blake2b(tok.encode(), digest_size=8).digest(),"little") % (2**32)
def embed(text:str)->np.ndarray:
    rs = np.random.RandomState(0)
    vec = np.zeros(DIM, dtype=np.float32)
    for t in _tok(text):
        rs = np.random.RandomState(_seed(t))
        vec += rs.randn(DIM).astype(np.float32)
    n = np.linalg.norm(vec) + 1e-8
    return (vec/n).astype(np.float32)
def embed_batch(texts): return np.stack([embed(t) for t in texts], axis=0)
