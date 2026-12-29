cd /tmp/work; rm -f done3; export OMP_NUM_THREADS=2
(python3 mirror.py 104 mend end >mend.log 2>&1; python3 face3.py plate plate >plate.log 2>&1; python3 phone.py pf flip 59 0.40 >pf.log 2>&1) &
(CHEST=1 BEND=4 SMOOTH=16 python3 mirror.py 89 mopen hero >mopen.log 2>&1; python3 face3.py even even >even.log 2>&1; python3 phone.py pz zoom 98 0.72 >pz.log 2>&1) &
(python3 face3.py nose nose >nose.log 2>&1; python3 face3.py plate2 plate2 >plate2.log 2>&1) &
wait; touch done3
