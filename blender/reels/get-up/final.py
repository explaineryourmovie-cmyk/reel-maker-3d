"""GET UP! in 1080x1920: every picture that is approved, shared out over the 18 machines. python final.py OUT full i/nc   (put `final.py` into final_request.txt and push: workflow get-up-final.yml)
The table = which script, which shot, which file numbers, how heavy one picture is. Files: OUT/<shot>_<number>.png, without words. FAST: every machine gets pictures of one or two shots, so nothing is built twice"""
import sys, os, subprocess
T = [('hook.py', 'fall', 0, 66, 1), ('hook.py', 'dream', 44, 116, 1), ('hook.py', 'room', 102, 168, 1), ('train.py', 'bury', 168, 228, 1),
     ('part2.py', 'power', 228, 276, 1), ('part2.py', 'blood', 276, 312, 1), ('part2.py', 'death', 312, 348, 1), ('part2.py', 'ride', 348, 384, 1),
     ('part4.py', 'duel', 1100, 1174, 1), ('part4.py', 'turn1', 48, 64, 1), ('part4.py', 'duel', 1190, 1220, 1), ('part4.py', 'turn2', 94, 114, 1), ('part4.py', 'duel', 1240, 1266, 1), ('part4.py', 'link', 140, 176, 1),
     ('part4.py', 'kill', 1478, 1532, 1), ('part4.py', 'sea', 1824, 1874, 1), ('part4.py', 'deep', 272, 332, 1), ('part3.py', 'echo', 356, 464, 1), ('part4.py', 'dark', 464, 488, 1), ('part3.py', 'real', 488, 524, 1), ('part4.py', 'wake', 524, 548, 1)]
def run(T):
    out, _, im = sys.argv[1:4]; i, n = map(int, im.strip('c').split('/')); Q = [(s, m, f, w) for s, m, a, b, w in T for f in range(a, b)]; tot = sum(q[3] for q in Q); acc = 0; mine = {}
    for s, m, f, w in Q:
        if int(acc / tot * n) == i: mine.setdefault((s, m), []).append(f)
        acc += w
    for (s, m), F in mine.items(): subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), s), out, 'full', '0/1c', ','.join(map(str, F))], check=True, env={**os.environ, 'GU_FINAL': '1', 'GU_THREADS': '1', 'GU_SHOTS': m})
if __name__ == '__main__': run(T)
