import sys, glob
from PIL import Image
files = sys.argv[2:]; out = sys.argv[1]
w, h = 960, 540; cols = 2; rows = (len(files)+1)//2
g = Image.new('RGB', (w*cols+10, (h+10)*rows), (255,0,255))
for i, f in enumerate(files):
    im = Image.open(f).convert('RGB').resize((w, h), Image.LANCZOS)
    g.paste(im, ((i%cols)*(w+10), (i//cols)*(h+10)))
g.save(out, quality=90)
