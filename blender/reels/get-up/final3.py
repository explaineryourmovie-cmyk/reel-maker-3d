"""a few single pictures of GET UP! in 1080x1920, one to a process: shares the last pictures of a slow run among machines that are free. python final3.py OUT full i/nc"""
import sys, os, subprocess
Q = [('part4.py', 'rise', f) for f in (581, 589, 597, 605)] + [('part5.py', 'back', f) for f in (740, 748, 756, 764, 804, 812, 820, 827)] + [('part5.py', 'weep', f) for f in (2867, 2875, 2883, 2891, 2899, 2907, 2915, 2923, 2943, 2947, 2951, 2955, 2991, 2995, 2999, 3003, 2990, 2994, 2998, 3002, 3007, 3008, 3009, 3010, 3018, 3026)]
if __name__ == '__main__':
    i, n = map(int, sys.argv[3].strip('c').split('/')); os.makedirs(sys.argv[1], exist_ok=True)
    for s, m, f in Q[i::n]: subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), s), sys.argv[1], 'full', '0/1c', str(f)], check=True, env={**os.environ, 'GU_FINAL': '1', 'GU_THREADS': '1', 'GU_SHOTS': m})
