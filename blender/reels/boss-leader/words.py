"""words of BOSS vs LEADER, same letters as ADVANCE: python3 words.py in.mp4 out.mp4 audio.wav [--crf 17] [--size 1080] [--t0 s]"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../advance'))
import importlib.util as U
s_ = U.spec_from_file_location('awords', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../advance/words.py')); W = U.module_from_spec(s_); s_.loader.exec_module(W)
W.W_ = [('GO!', .755, 250, 1.19, 2.23, 1.), ('ATTACK!', .80, 150, 7.18, 8.12, .6), ("Advance.", .775, 128, 12.16, 12.98, 0),
        ('"I won."', .165, 120, 38.10, 39.5, 0)]
if __name__ == '__main__': W.main()
