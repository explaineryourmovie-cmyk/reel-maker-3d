"""a few frames of part5.py again on the 18 machines: write the file numbers here, put part5_fix.py into render_request.txt and push. Result in out/part5_fix"""
import sys, runpy, os
FILES = '620-640,683-847,2848-3033'
F = ','.join(str(k) for r in FILES.split(',') for a, b in [(r.split('-') * 2)[:2]] for k in range(int(a), int(b) + 1))
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.argv = [H + '/part5.py', *sys.argv[1:4], F]; runpy.run_path(H + '/part5.py', run_name='__main__')
