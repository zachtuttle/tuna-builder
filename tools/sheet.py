import sys,glob
from PIL import Image,ImageDraw
out,W,s=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);fs=sys.argv[4:]
H=(len(fs)+W-1)//W;o=Image.new('RGB',(W*s,H*s),'#7fa3ab')
for i,f in enumerate(fs):
    im=Image.open(f).convert('RGBA');im.thumbnail((s-6,s-6));o.paste(im,(i%W*s+3,i//W*s+3),im);ImageDraw.Draw(o).text((i%W*s+5,i//W*s+5),f.split('/')[-1],fill='red')
o.save(out)
