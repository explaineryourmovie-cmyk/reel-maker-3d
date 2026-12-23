"""Stops a render that still waits or runs on Kaggle, so it doesn't block one of the two places there or use up free hours. A finished one is left alone.
python3 kaggle_stop.py "reel gpu render" ["reel gpu render 2"]     Kaggle has no stop command, so its notebook is deleted; the next render makes a new one."""
import subprocess, sys
from kaggle.api.kaggle_api_extended import KaggleApi

api = KaggleApi()
api.authenticate()
user = api.get_config_value('username')
for name in sys.argv[1:]:
    slug = user + '/' + name.strip().replace(' ', '-')
    s = subprocess.run(['kaggle', 'kernels', 'status', slug], capture_output=True, text=True).stdout.strip()
    print(s)
    if 'queued' in s.lower() or 'running' in s.lower():
        p = subprocess.run(['kaggle', 'kernels', 'delete', slug, '-y'], capture_output=True, text=True)
        print(p.stdout, p.stderr[-400:])
