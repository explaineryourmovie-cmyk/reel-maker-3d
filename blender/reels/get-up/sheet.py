import sys
from PIL import Image
a=[Image.open(f'/tmp/s/{n}.png').resize((400,711)) for n in sys.argv[2:]];o=Image.new('RGB',(400*len(a),711));[o.paste(i,(400*k,0)) for k,i in enumerate(a)];o.save(sys.argv[1],quality=90)
