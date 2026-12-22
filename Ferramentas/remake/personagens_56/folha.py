import sys
from PIL import Image
L=[Image.open(f'/home/claude/chars/img_{i}.jpg') for i in sys.argv[2:]]; w,h=L[0].size; s=.4; w2,h2=int(w*s),int(h*s); c=3
W=Image.new('RGB',(w2*c,h2*-(-len(L)//c)))
for k,i in enumerate(L): W.paste(i.resize((w2,h2),Image.LANCZOS),((k%c)*w2,(k//c)*h2))
W.save(sys.argv[1],quality=88)
