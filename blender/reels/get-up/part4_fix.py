"""a few frames of part4.py again on the 18 machines: write the file numbers here, put part4_fix.py into render_request.txt and push. Result in out/part4_fix"""
import sys, runpy, os
FILES = '773-775,2836-3051'
F = ','.join(str(k) for r in FILES.split(',') for a, b in [(r.split('-') * 2)[:2]] for k in range(int(a), int(b) + 1))
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.argv = [H + '/part4.py', *sys.argv[1:4], F]; runpy.run_path(H + '/part4.py', run_name='__main__')
