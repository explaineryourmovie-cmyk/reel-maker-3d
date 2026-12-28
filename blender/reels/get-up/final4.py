"""a few single pictures of GET UP! in 1080x1920, one to a process: shares the last pictures of a slow run among machines that are free. python final4.py OUT full i/nc"""
import sys, os, subprocess
Q = [('part5.py', 'weep', f) for f in (*range(2892, 2899), *range(2900, 2907), *range(2908, 2915), *range(2916, 2923), 2988, 2989, 2992, 2993, 2996, 2997, 3000, 3001)]
if __name__ == '__main__':
    i, n = map(int, sys.argv[3].strip('c').split('/')); os.makedirs(sys.argv[1], exist_ok=True)
    for s, m, f in Q[i::n]: subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), s), sys.argv[1], 'full', '0/1c', str(f)], check=True, env={**os.environ, 'GU_FINAL': '1', 'GU_THREADS': '1', 'GU_SHOTS': m})
