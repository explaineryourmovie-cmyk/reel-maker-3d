"""The mix that beat the old opening with fresh viewers (29 Dec): the first reel's ride on the giant's glove (its pictures 0-12, up to the touch), match cut on the blow into open9's slow punch (t 80), the quiet after it at double speed so that 10 YEARS LATER comes at 6 s.
python open10_join.py OPEN8 NEW9 OLD RAW OUT WIDTH [i/n] FIRST(finished pictures of the first reel, %04d.png)      L = which picture of open9's clock is shown when"""
import sys, os, shutil
FIRST = sys.argv.pop(); HERE = os.path.dirname(os.path.abspath(__file__)); _s = open(HERE + '/open9_join.py').read().split("if __name__ ==")[0]
i, j = _s.index("    if 73 <= n < 94:"), _s.index("    if 160 <= n < 170:")
exec(compile((_s[:i] + "    if 73 <= n < 104: hj.call(out, 'DAD?', n - 73, 31)\n    if 108 <= n < 134: hj.call(out, 'GET UP!', n - 108, 26)\n" + _s[j:]).replace('__file__', repr(HERE + '/open9_join.py')), 'open9_join', 'exec'))
RIDE = 13; L = [*range(80, 164), *range(164, 212, 2), *range(212, END)]; N = RIDE + len(L)
def pic(k):
    """picture k of the mix"""
    p = '%s/%04d.png' % (OUT, k)
    if os.path.exists(p): return
    if k < RIDE: rs('%s/%04d.png' % (FIRST, k), p); return
    t = L[k - RIDE]; one(t); os.replace('%s/%04d.png' % (OUT, t), p)
if __name__ == '__main__':
    base = OUT
    for k in range(pi, N, pn):
        d = '%s/%04d.png' % (base, k)
        if not os.path.exists(d): OUT = '%s/w%d' % (base, pi); os.makedirs(OUT + '/t', exist_ok=True); pic(k); os.replace('%s/%04d.png' % (OUT, k), d)
