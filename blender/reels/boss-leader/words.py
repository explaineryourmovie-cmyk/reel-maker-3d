"""words of BOSS vs LEADER, same letters as ADVANCE: python3 words.py in.mp4 out.mp4 audio.wav [--crf 17] [--size 1080] [--t0 s]"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../advance'))
import importlib.util as U
s_ = U.spec_from_file_location('awords', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../advance/words.py')); W = U.module_from_spec(s_); s_.loader.exec_module(W)
W.W_ = [('GO.', .755, 230, 2.27, 3.30, .7), ("LET'S GO.", .775, 128, 12.12, 12.98, 0), ('Advance...', .165, 104, 24.45, 25.28, 0),
        ('I SAID', .775, 150, 26.45, 27.20, .5), ('ADVANCE,', .775, 196, 27.20, 27.79, 1), ('GOD', .775, 230, 27.79, 28.07, 1), ('DAMMIT!', .775, 214, 28.07, 29.03, 1), ('"I won."', .165, 120, 33.35, 34.75, 0)]
if __name__ == '__main__': W.main()
