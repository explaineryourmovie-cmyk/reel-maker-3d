"""all new shots of 0:07.6-0:21.6 in one render: train2.py (power, blood, death, ride) + fight3.py (duel, kill, sea). python part2.py OUT draft|full i/n|i/nc [frames]"""
import train2 as t2, fight3 as f3, hook as hk, bpy
from rich import MATS
def fresh(C):
    def go(c):      # every shot has its own shirt, blood and dirt: no material of the shot before may live on under the same name
        ks = ('son', 'dad', 'giant', 'gl'); [MATS.pop(k) for k in list(MATS) if k.startswith(ks)]; [bpy.data.materials.remove(m) for m in list(bpy.data.materials) if m.name.startswith(ks)]; return C(c)
    return go
hk.SHOTS = SHOTS = {n: (fresh(C), a, b) for n, (C, a, b) in {**t2.SHOTS, **f3.SHOTS}.items()}; hk.END = 384
if __name__ == '__main__': hk.main()
