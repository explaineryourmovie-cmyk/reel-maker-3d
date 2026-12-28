"""the new opening of GET UP! in 1080x1920: fight = open8.py's pictures (numbered on its own clock), slow = open9.py's killing punch (numbered on the reel's clock). Every process gets every n-th picture, so slow ones are shared out. python final5.py OUT full i/nc"""
import sys, os, subprocess
if __name__ == '__main__':
    if os.environ.get('GU_ONE'):
        import hook, open8, open9
        hook.SHOTS = dict(fight=(open8.Open8, 0, open8.N7), slow=(open9.Open9, open9.T0, open9.T1)); hook.main()
    else:
        PLAY = [*range(14, 36), *range(36, 47, 2), *range(47, 77)]; Q = [('slow', f) for f in range(58, 166)] + [('fight', f) for f in (*PLAY, *range(134, 225))]
        i, n = map(int, sys.argv[3].strip('c').split('/')); os.makedirs(sys.argv[1], exist_ok=True)
        for m in ('slow', 'fight'):
            F = ','.join(str(f) for s, f in Q[i::n] if s == m)
            if F: subprocess.run([sys.executable, os.path.abspath(__file__), sys.argv[1], 'full', '0/1c', F], check=True, env={'GU_THREADS': '1', **os.environ, 'GU_FINAL': '1', 'GU_ONE': '1', 'GU_SHOTS': m})
