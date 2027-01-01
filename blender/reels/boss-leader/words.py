"""words of BOSS vs LEADER, same letters as ADVANCE: python3 words.py in.mp4 out.mp4 audio.wav [--crf 17] [--size 1080] [--t0 s]"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../advance'))
import importlib.util as U, numpy as np
from PIL import Image
s_ = U.spec_from_file_location('awords', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../advance/words.py')); W = U.module_from_spec(s_); s_.loader.exec_module(W)
W.W_ = [('GO!', .755, 250, 1.19, 2.23, 1.), ('ATTACK!', .80, 150, 7.18, 8.12, .6), ("Advance.", .775, 128, 12.16, 12.98, 0),
        ('"I won."', .165, 120, 38.10, 39.5, 0), ('War has', .137, 122, 41.1, 60, 0), ('no winners.', .197, 122, 41.1, 60, 0)]
_lay, E0 = W.lay, 41.1
def lay(im, t):
    """the last line: slow fade, the sky goes darker behind it so it reads on the bright clouds"""
    if t < E0: return _lay(im, t)
    a = min(1, (t - E0) / .55); a = a * a * (3 - 2 * a); y = np.linspace(0, 1, im.height, dtype=np.float32)[:, None, None]; k = 1 - .58 * np.clip((.34 - y) / .14, 0, 1)
    return Image.blend(im, _lay(Image.fromarray((np.asarray(im) * k).astype(np.uint8)), t), a)
W.lay = lay
if __name__ == '__main__': W.main()
