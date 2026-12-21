
import os, hashlib
W = os.environ["CS_WORKDIR"]
for _n in ["doc_7.csv", "doc_9.csv"]:
    _p = f"{W}/.cache/{_n}"
    if not os.path.exists(_p): raise FileNotFoundError(_n + ": project file gone; fetch it again with project_read")
    if hashlib.sha256(open(_p, "rb").read()).hexdigest() != open(_p + ".sha256").read().split()[0]:
        os.remove(_p); raise RuntimeError(_n + ": project file changed")
exec(open(f"{W}/.cache/r12_figs_a.py").read(), globals())
