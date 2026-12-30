"""vê os LENDA com textura SEM Unity: corre o próprio bloco TEXTURA do ITM_Vivo.shader (passado a GLSL) sobre os .bytes do jogo. python3 ver58.py saida.jpg kart..."""
import sys,os,re,struct,numpy as np,moderngl,cv2
H=os.path.dirname(os.path.abspath(__file__)); R=H+'/../../../Assets/ITM_Jogo/Resources/'
b=open(R+'ITM_Shaders/ITM_Vivo.shader').read(); b=b[b.index('// <<< TEXTURA'):b.index('// >>> TEXTURA')]
b=re.sub(r'\(float3x3\)','',b); b=re.sub(r'\bfloat([234])\b',r'vec\1',b); b=re.sub(r'\bfrac\(','fract(',b); b=re.sub(r'\blerp\(','mix(',b); b=re.sub(r'\batan2\(','atan(',b); b=re.sub(r'\bsaturate\(','sat(',b); b=re.sub(r'SAMPLE_TEXTURE2D_ARRAY_GRAD\(_TexKart, sampler_TexKart, (.+?), cam, (.+?), (.+?)\);',r'textureGrad(_TexKart, vec3(\1, cam), \2, \3);',b)
VS='''#version 330
in vec3 p; in vec3 n; in vec2 uv; in vec4 c; uniform mat4 vp; uniform vec3 des; uniform vec3 sx; out vec3 po,no,ws,nw; out vec2 m; out vec4 cc;
void main(){po=p;no=n;ws=p*sx+des;nw=n*sign(sx);m=uv;cc=c;gl_Position=vp*vec4(ws,1);}'''
FS='''#version 330
uniform sampler2DArray _TexKart; uniform float ligado; uniform float vidro; uniform vec3 olho; uniform vec3 sx; in vec3 po,no,ws,nw; in vec2 m; in vec4 cc; out vec4 f;
float sat(float x){return clamp(x,0.,1.);}
'''+b+'''
vec3 lin(vec3 c){return mix(c/12.92,pow((c+.055)/1.055,vec3(2.4)),step(.04045,c));}
vec3 ceu(vec3 d,float r){float y=d.y; vec3 c=mix(vec3(.30,.34,.50),vec3(.55,.72,1.05),smoothstep(-.1,.7,y)); c=mix(vec3(.16,.17,.24),c,smoothstep(-.25,.10+r*.3,y)); float cx=smoothstep(.75-r*.5,.95,dot(d,normalize(vec3(.4,.8,.3)))); return c+cx*vec3(2.2,2.1,1.9)*(1.-r*.7);}
void main(){ if(vidro>.5){f=vec4(.62,.80,.90,.34);return;}
 vec3 cor=lin(cc.rgb); float metal=m.y,liso=m.x,luz=0.; if(metal>1.5){metal=0.;luz=1.;} vec3 n2=normalize(no); float tipo=round((1.-cc.a)*31.875); vec3 dx=dFdx(po),dy=dFdy(po);
 if(ligado>.5&&tipo>.5&&luz<.5) ItmTextura(tipo,po,dx,dy,m.x,cor,metal,liso,n2);
 vec3 N=normalize(n2*sign(sx)),Vw=normalize(olho-ws),L=normalize(vec3(.5,.75,.42)),h=normalize(L+Vw); float r=max(.03,(1.-liso)*(1.-liso)); float nl=max(dot(N,L),0.),nh=max(dot(N,h),0.),nv=max(dot(N,Vw),.02),lh=max(dot(L,h),0.); float d=r*r/(3.14*pow(nh*nh*(r*r-1.)+1.,2.)); vec3 F0=mix(vec3(.04),cor,metal); float spec=d/(4.*max(.1,lh*lh)*(r+.5));
 vec3 o=(cor*(1.-metal)*.96+F0*min(spec,12.))*nl*vec3(2.0,1.95,1.8); o+=cor*(1.-metal)*ceu(N,1.)*.75; vec3 rf=reflect(-Vw,N); o+=ceu(rf,sqrt(r))*(F0+(max(vec3(liso),F0)-F0)*pow(1.-nv,4.))/(r*r+1.); o+=cor*luz*1.6; o=o/(1.+o*.18); f=vec4(pow(clamp(o,0.,1.),vec3(1./2.2)),1.);}'''
g=moderngl.create_standalone_context(backend='egl'); g.gc_mode='auto'; prog=g.program(VS,FS)
q=open(R+'ITM_Shaders/ITM_TexKart.bytes','rb').read(); n,L=struct.unpack('<ii',q[4:12]); o=12; T=[]
for _ in range(n): l,=struct.unpack('<i',q[o:o+4]); T.append(cv2.cvtColor(cv2.imdecode(np.frombuffer(q[o+4:o+4+l],'u1'),-1),cv2.COLOR_BGRA2RGBA)); o+=4+l
ta=g.texture_array((L,L,n),4,np.stack(T).tobytes()); ta.build_mipmaps(); ta.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR); ta.use(0)
EXTRA=os.environ.get('PRONTO','')
TOON=dict(pneu=('26262b',10,0,0),madeira=('b8763c',3,.4,0),madeira_esc=('7a4a26',3,.4,0),ferrugem=('9a5a32',14,.2,.3),chapa=('9aa1aa',16,.45,.6),metal=('c9ced6',5,.72,.85),jante=('e8b43a',5,.72,.85),det=('ffc93c',1,.7,0),preto=('1b1c22',11,.45,0))
PALETA={}
def existe(nm): return os.path.exists(EXTRA+'/'+nm+'.bytes') or os.path.exists(R+'ITM_Teste/'+nm+'.bytes')
def le(nm):
    a,S=le0(nm)
    if S[0][0]=='vivo' or not nm.startswith('roda'): return a,S
    A=[];J=[];t0=0; raio=float(np.hypot(a['f'][:,1],a['f'][:,2]).max())   # roda toon -> viva (igual ao RodaViva do C#)
    for m,I in S:
        c,t,l,me=TOON[m]; c=PALETA.get(m,c); v=a[I].copy(); v['c'][:,:3]=[int(c[i:i+2],16) for i in(0,2,4)]; v['c'][:,3]=255-8*t; v['f'][:,6]=raio/64 if t==10 else l; v['f'][:,7]=me; A.append(v); J.append(np.arange(len(I))+t0); t0+=len(I)
    return np.concatenate(A),[('vivo',np.concatenate(J).astype('<i4'))]
def le0(nm):
    f=EXTRA+'/'+nm+'.bytes'; b=open(f if EXTRA and os.path.exists(f) and not VELHO[0] else R+'ITM_Teste/'+nm+'.bytes','rb').read(); nv,ns=struct.unpack('<ii',b[4:12]); a=np.frombuffer(b,dtype=[('f','<f4',8),('c','u1',4)],count=nv,offset=12); o=12+36*nv; S=[]
    for _ in range(ns): l,=struct.unpack('<i',b[o:o+4]); m=b[o+4:o+4+l].decode(); o+=4+l; k,=struct.unpack('<i',b[o:o+4]); S.append((m,np.frombuffer(b,'<i4',k,o+4))); o+=4+4*k
    return a,S
def olha(e,a,u=(0,1,0)): e,a=np.array(e,float),np.array(a,float); f=a-e; f/=np.linalg.norm(f); s=np.cross(f,u); s/=np.linalg.norm(s); u=np.cross(s,f); M=np.eye(4); M[0,:3],M[1,:3],M[2,:3]=s,u,-f; M[:3,3]=-M[:3,:3]@e; return M
def persp(fy,asp,z0,z1): f=1/np.tan(np.radians(fy)/2); return np.array([[f/asp,0,0,0],[0,f,0,0],[0,0,(z1+z0)/(z0-z1),2*z1*z0/(z0-z1)],[0,0,-1,0]])
FUNDO=[.30,.35,.56];VELHO=[False];W_,H_=1000,667
def desenha(k,vista,lig,rodas):
    fb=g.framebuffer([g.renderbuffer((W_,H_),4,samples=4)],g.depth_renderbuffer((W_,H_),samples=4)); fb.use(); fb.clear(*FUNDO,1.); g.enable(moderngl.DEPTH_TEST); e,a,fy=vista; vp=persp(fy,W_/H_,5,2000)@np.diag([-1,1,1,1])@olha(np.array(e)*[-1,1,1],np.array(a)*[-1,1,1])@np.diag([-1,1,1,1]); prog['vp'].write(vp.T.astype('f4').tobytes()); prog['olho']=tuple(e); prog['ligado']=float(lig)
    P=[(k if '_' in k else f'kg_{k}_5',(0,0,0),1.)]+rodas
    for ps in(0,1):
        for nm,d,sx in P:
            if not existe(nm): continue
            a_,S=le(nm); vb=g.buffer(a_.tobytes()); prog['des']=d; prog['sx']=sx if isinstance(sx,tuple) else (sx,1.,1.)
            for m,I in S:
                v=m=='vidro_claro'
                if v!=(ps==1): continue
                prog['vidro']=float(v); g.enable(moderngl.BLEND) if v else g.disable(moderngl.BLEND); va=g.vertex_array(prog,[(vb,'3f 3f 2f 4f1','p','n','uv','c')],g.buffer(I.astype('<i4').tobytes())); va.render()
    r=g.framebuffer([g.renderbuffer((W_,H_),4)]); g.copy_framebuffer(r,fb); return cv2.cvtColor(np.ascontiguousarray(np.frombuffer(r.read(components=3),"u1").reshape(H_,W_,3)[::-1,::-1]),cv2.COLOR_RGB2BGR)
if __name__=='__main__':
    sys.path.insert(0,H+'/../lendas_56'); import json; RD=json.load(open('/tmp/rodas.json')) if os.path.exists('/tmp/rodas.json') else [[62,21,21,19,38],[-60,24,24,24,38]]
    LN=[]
    for k in sys.argv[2:]:
        rod=[(f'roda_l5_{k}_{e}',(s*x,z,y),float(s)) for e,(y,z,Rr,Ww,x) in zip('ft',RD) for s in(1,-1)]
        V=[((210,125,265),(0,30,0),36),((120,75,130),(24,22,40),32),((-225,135,-250),(0,32,0),36)]
        for lig in(0,1): LN.append(np.hstack([desenha(k,v,lig,rod) for v in V]))
    cv2.imwrite(sys.argv[1],np.vstack(LN),[1,90])
