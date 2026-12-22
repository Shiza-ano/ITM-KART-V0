"""alcatifa da pizzaria (repete nos 4 lados): roxa com confetis, serpentinas e estrelas. Desenho nosso."""
import cairocffi as ca,random,math,os
N=1024; r=random.Random(7); s=ca.ImageSurface(ca.FORMAT_ARGB32,N,N); g=ca.Context(s); h=lambda c:[int(c[i:i+2],16)/255 for i in(0,2,4)]
g.set_source_rgb(*h('43307e')); g.paint(); C=['d8468a','35b4c8','f0b040','7a5ad8','5a46a0','e8e0f8']
def rep(f,x,y):
    for dx in(-N,0,N):
        for dy in(-N,0,N): g.save(); g.translate(x+dx,y+dy); f(); g.restore()
for i in range(130):
    x,y,a,c,t=r.random()*N,r.random()*N,r.random()*6.28,h(r.choice(C)),r.choice('ccccsstez'); q=r.uniform(.7,1.2)
    def f():
        g.rotate(a); g.scale(q,q); g.set_source_rgb(*c); g.set_line_cap(1)
        if t=='c': g.rectangle(-22,-7,44,14); g.fill()
        elif t=='s': g.move_to(-46,0); g.curve_to(-26,-34,-16,34,4,0); g.curve_to(16,-26,30,26,46,0); g.set_line_width(11); g.stroke()
        elif t=='t': g.move_to(0,-20); g.line_to(20,16); g.line_to(-20,16); g.close_path(); g.set_line_width(7); g.stroke()
        elif t=='z': g.arc(0,0,12,0,6.3); g.fill()
        else: [g.line_to(math.sin(k*.6283)*(26 if k%2==0 else 11),-math.cos(k*.6283)*(26 if k%2==0 else 11)) for k in range(10)]; g.close_path(); g.fill()
    rep(f,x,y)
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../Assets/ITM_Jogo/Favela/Texturas/alcatifa.png'); s.write_to_png('/tmp/alc.png')
import cv2; im=cv2.imread('/tmp/alc.png'); cv2.imwrite(R,im); cv2.imwrite('/tmp/alc.jpg',cv2.resize(im,(400,400),interpolation=3))
