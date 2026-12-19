import sys
from PIL import Image
T=sys.argv[1].split(); p=sys.argv[3] if len(sys.argv)>3 else "i"; n=len(T); cols=5; rows=(n+cols-1)//cols
s=Image.new('RGB',(cols*216,rows*384))
for i,t in enumerate(T): s.paste(Image.open(f'/tmp/{p}_{t}.jpg').resize((216,384)),((i%cols)*216,(i//cols)*384))
s.save(sys.argv[2])
