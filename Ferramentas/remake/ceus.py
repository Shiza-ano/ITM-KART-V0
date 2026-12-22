# 21/12 (noite): CÉUS PINTADOS para os mapas sem fotografia de céu (antes: "Skybox/Procedural" ou o céu roxo às riscas do
# Karting). Um panorama 2048x1024 por mapa: degradê + nuvens iluminadas pelo sol do mapa + estrelas/lua/aurora/planetas.
#   python3 Ferramentas/remake/ceus.py [mapa...]   -> Assets/Textures/Ceus/ceu_<mapa>.png
import numpy as np, json, sys, os, cv2
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); W,H=2048,1024
u,v=np.meshgrid((np.arange(W)+.5)/W,(np.arange(H)+.5)/H); lon=(.5-u)*2*np.pi; lat=np.pi/2-v*np.pi   # como o Skybox/Panoramic do Unity
D=np.stack([np.cos(lat)*np.cos(lon),np.sin(lat),np.cos(lat)*np.sin(lon)],-1).astype(np.float32); alt=np.degrees(lat).astype(np.float32)
hexa=lambda h:np.array([int(h[i:i+2],16)/255 for i in(0,2,4)],np.float32)
def ruido(P,seed):
    g=np.random.RandomState(seed).rand(64,64,64).astype(np.float32); i=np.floor(P).astype(int); f=(P-i); f=f*f*(3-2*f); r=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1): r=r+g[(i[...,0]+a)&63,(i[...,1]+b)&63,(i[...,2]+c)&63]*(f[...,0] if a else 1-f[...,0])*(f[...,1] if b else 1-f[...,1])*(f[...,2] if c else 1-f[...,2])
    return r
def fbm(P,seed,o=6):
    r=0;a=.5
    for k in range(o): r=r+a*ruido(P*2**k,seed+k); a*=.5
    return r
def passo(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def ceu(nome,topo,meio,hor,chao,sol=None,solCor='ffffff',solTam=2.2,nuv=.45,nuvL='ffffff',nuvS='8090b0',estrelas=0,lua=None,aurora=None,nebula=None,planeta=None,seed=1,altN=1.):
    t,m,h,c=map(hexa,(topo,meio,hor,chao)); a=alt[...,None]
    I=np.where(a<18,h+(m-h)*passo(0,18,a),m+(t-m)*passo(18,75,a)); I=np.where(a<0,h+(c-h)*passo(0,-12,a) if False else h+(c-h)*np.clip(-a/12,0,1),I)
    if estrelas:
        r=np.random.RandomState(seed+50); n=estrelas; z=r.uniform(.03,1,n); L=r.uniform(0,2*np.pi,n); b=r.power(.35,n)*.9+.1; E=np.zeros((H,W),np.float32)
        x=(L/(2*np.pi)*W).astype(int)%W; y=((.5-np.arcsin(z)/np.pi)*H).astype(int); E[y,x]=b; E=np.maximum(E,cv2.GaussianBlur(E*(E>.75),(0,0),1.1)*4); tint=np.array([1,.95,.9]) if seed%2 else np.array([.88,.94,1]); I=I+E[...,None]*tint*passo(2,14,a)
    if nebula:
        for k,(cor,f,q) in enumerate(nebula): n=fbm(D*f+7*k,seed+70+9*k); I=I+hexa(cor)*(passo(.5,.78,n)*q)[...,None]
    if planeta:
        for (az,el,raio,cor,anel) in planeta:
            p=np.array([np.cos(np.radians(el))*np.cos(np.radians(az)),np.sin(np.radians(el)),np.cos(np.radians(el))*np.sin(np.radians(az))]); ang=np.degrees(np.arccos(np.clip(D@p,-1,1))); d=ang/raio
            ex=np.cross(p,[0,1,0]); ex/=np.linalg.norm(ex); ey=np.cross(ex,p); X=np.degrees(D@ex)/raio; Y=np.degrees(D@ey)/raio; frente=(D@p)>0
            Z=np.sqrt(np.clip(1-X*X-Y*Y,0,1)); luz=np.clip(-.55*X+.45*Y+.7*Z,0.06,1); faixa=.8+.35*fbm(np.stack([X*.6,Y*4,Z*.6],-1)*1.6+9,seed+90,4)
            k=((1-passo(.985,1.0,d))*frente)[...,None]; I=I*(1-k)+hexa(cor)*(luz*faixa)[...,None]*k; I=I+hexa(cor)*(np.exp(-np.clip(d-1,0,9)*7)*(d>=1)*frente*.35)[...,None]
            if anel:
                q=np.sqrt(X*X+(Y*3.4+X*.9)**2); g=(passo(1.35,1.42,q)*(1-passo(2.1,2.2,q))*(.55+.45*np.sin(q*38)))*frente*((d>1)|((Y*3.4+X*.9)<0)); I=I*(1-g[...,None]*.7)+hexa(anel)*(g*.85)[...,None]
    if aurora:
        az=np.degrees(np.arctan2(D[...,2],D[...,0]))
        for k,(cor,cor2,base,amp,q) in enumerate(aurora):
            P=np.stack([np.cos(np.radians(az))*1.6,np.sin(np.radians(az))*1.6,np.full_like(az,k*5.)],-1).astype(np.float32); linha=base+amp*(fbm(P+3,seed+200+k,3)-.45)*2; s=alt-linha
            raios=.45+.75*fbm(np.stack([np.cos(np.radians(az))*22,np.sin(np.radians(az))*22,alt*.02+k],-1).astype(np.float32),seed+230+k,3); cort=passo(-1.5,1.2,s)*np.exp(-np.clip(s,0,99)/13)*raios*passo(.32,.6,fbm(P*1.3+11,seed+260+k,3))
            f=np.clip(s/22,0,1)[...,None]; I=I+(hexa(cor)*(1-f)+hexa(cor2)*f)*(cort*q)[...,None]
    sd=None
    if sol is not None:
        e,r=np.radians(sol[0]),np.radians(sol[1]); sd=np.array([-np.sin(r)*np.cos(e),np.sin(e),-np.cos(r)*np.cos(e)]); ca=np.clip(D@sd,-1,1); ang=np.degrees(np.arccos(ca)); sc=hexa(solCor)
        I=I+sc*(np.exp(-ang/22)*.34+np.exp(-ang/6)*.35)[...,None]
        disco=1-passo(solTam*.93,solTam,ang); I=I*(1-disco[...,None])+np.minimum(1,sc*.4+.62)*disco[...,None]
    if lua:
        e,r,tam=np.radians(lua[0]),np.radians(lua[1]),lua[2]; ld=np.array([np.cos(e)*np.cos(r),np.sin(e),np.cos(e)*np.sin(r)]); ang=np.degrees(np.arccos(np.clip(D@ld,-1,1))); lc=hexa(lua[3] if len(lua)>3 else 'f2f0e2')
        I=I+lc*(np.exp(-ang/10)*.22)[...,None]; k=1-passo(tam*.95,tam,ang); cr=.78+.35*fbm(D*26,seed+40,4); I=I*(1-k[...,None])+lc*cr[...,None]*k[...,None]
        if sd is None: sd=ld
    if nuv>0:
        P=(D/np.clip(D[...,1:2]+.16,.07,9)*altN*1.15).astype(np.float32); n=fbm(P+20,seed+100,6); lim=.62-nuv*.3; den=passo(lim,lim+.13,n)*passo(1.5,11,alt)
        off=(sd if sd is not None else np.array([.5,.6,.2])); n2=fbm(P+20+np.array([off[0],.25,off[2]],np.float32)*.16,seed+100,6); luz=np.clip(.55+(n-n2)*5.5,0,1)[...,None]
        cn=hexa(nuvS)+(hexa(nuvL)-hexa(nuvS))*luz; den=den*.94*(1-.35*passo(45,85,alt)); I=I*(1-den[...,None])+cn*den[...,None]
    I=I+(np.random.RandomState(9).rand(H,W,1)-.5)/170
    p=f'{R}/Assets/Textures/Ceus/ceu_{nome}.png'; cv2.imwrite(p,(np.clip(I,0,1)*255+.5).astype(np.uint8)[...,::-1],[cv2.IMWRITE_PNG_COMPRESSION,7]); return I
def solde(m):
    e=json.loads(json.load(open(f'{R}/Assets/ITM_Jogo/Editor/Mapas/ITM_{m}.json'))['extra']) if isinstance(json.load(open(f'{R}/Assets/ITM_Jogo/Editor/Mapas/ITM_{m}.json'))['extra'],str) else json.load(open(f'{R}/Assets/ITM_Jogo/Editor/Mapas/ITM_{m}.json'))['extra']; return (e.get('solAlt',35),e.get('solRumo',40))
N=dict(estrelas=2600,nuv=.32); T={
 'Autodestruicao':dict(topo='1a0508',meio='5a1410',hor='ff6a24',chao='3a0a06',sol=1,solCor='ff8040',nuv=.75,nuvL='ff7a38',nuvS='2a0c10',seed=3),
 'Arena':dict(topo='3a3a90',meio='8a6ab8',hor='ffb890',chao='c07a80',sol=1,solCor='ffb080',nuv=.5,nuvL='ffd0b0',nuvS='7a5a98',seed=5),
 'Batalha':dict(topo='4a6ab8',meio='a898c8',hor='ffc080',chao='b07850',sol=1,solCor='ffc080',nuv=.55,nuvL='ffe0b8',nuvS='8a6a80',seed=7),
 'BolsaCripto':dict(topo='081038',meio='123060',hor='1f6a80',chao='0a2030',lua=(42,30,4),nuvL='4a78a8',nuvS='0c1a38',seed=9,**N),
 'Canyon':dict(topo='4a68c0',meio='b088b8',hor='ffc078',chao='c07848',sol=1,solCor='ffb060',nuv=.42,nuvL='ffdcb0',nuvS='a06a80',seed=11),
 'Descida':dict(topo='4a88cc',meio='90bce0',hor='eef4f8',chao='c8d4dc',sol=1,solCor='fff4d8',nuv=.6,nuvL='ffffff',nuvS='98aec4',seed=13),
 'Espectro':dict(topo='140a38',meio='38186a',hor='8a3aa8',chao='240c40',lua=(34,60,7,'e8b0ff'),nuvL='9a50c8',nuvS='1a0c34',nebula=[('7020b0',1.6,.55),('c02890',2.1,.35)],seed=15,**N),
 'EspectroAB':dict(topo='180828',meio='58164a',hor='e0502a',chao='38100c',lua=(30,140,6,'ffb0a0'),nuvL='c84a40',nuvS='200a24',nebula=[('8a1860',1.7,.5)],seed=17,**N),
 'Evereste':dict(topo='1a4aa8',meio='5a94dc',hor='dcecfa',chao='c0d2e6',sol=1,solCor='fff8e8',nuv=.42,nuvL='ffffff',nuvS='90a8cc',seed=19),
 'Galactico':dict(topo='05040f',meio='0e0a26',hor='1c1040',chao='05040f',estrelas=6000,nuv=0,nebula=[('5a2ab0',1.3,.8),('1a6ab0',1.9,.6),('c03a80',2.6,.45)],planeta=[(40,24,13,'e09a58','ffd8a0'),(200,38,6,'6ab0e0',None),(300,16,4,'c05a48',None)],seed=21),
 'Liberdade':dict(topo='3a3a88',meio='a868a0',hor='ffb070',chao='b06a50',sol=1,solCor='ffb070',nuv=.5,nuvL='ffc8a0',nuvS='704a80',seed=23),
 'Mecha':dict(topo='0c1a38',meio='22406a',hor='5a8aa8',chao='1a2a3c',lua=(40,200,5),nuvL='7898b8',nuvS='16243c',seed=25,estrelas=1500,nuv=.6),
 'Minhocao':dict(topo='101a40',meio='30325e',hor='a86858',chao='3a2a34',lua=(46,250,4),nuvL='8a6a80',nuvS='1a1c38',seed=27,**N),
 'Monaco':dict(topo='1a5cc8',meio='5aa4ec',hor='e4f2fc',chao='c4d8e8',sol=1,solCor='fff6dc',nuv=.36,nuvL='ffffff',nuvS='a4bcdc',seed=29),
 'MonacoAB':dict(topo='5a70c8',meio='b08ad0',hor='ffc8cc',chao='c088a0',sol=1,solCor='ffc8c0',nuv=.5,nuvL='ffe4e8',nuvS='9a78b8',seed=31),
 'Natal':dict(topo='101c50',meio='26427e',hor='a890c0',chao='a8b4d8',estrelas=3200,nuv=.12,nuvL='8aa0d0',nuvS='26386c',aurora=[('30ffa0','6050ff',20,16,.95),('50ffd0','b050e0',34,14,.7),('40ff80','3080ff',12,9,.55)],seed=33),
 'NeoPorto':dict(topo='0c0830',meio='341468',hor='d02a90',chao='1c0c38',lua=(28,80,8,'ffc0f0'),nuvL='a03aa8',nuvS='140a34',seed=35,**N),
 'Paulista':dict(topo='101838',meio='2a3260',hor='a06078',chao='30283c',lua=(44,10,4),nuvL='7a6a8a',nuvS='181c38',seed=37,**N),
 'PortoAB':dict(topo='3a58b0',meio='a088c0',hor='ffbc78',chao='b88068',sol=1,solCor='ffb868',nuv=.48,nuvL='ffdcb4',nuvS='8068a0',seed=39),
 'Reentrada':dict(topo='080420',meio='38125a',hor='ff8038',chao='602010',sol=1,solCor='ffc090',estrelas=2500,nuv=.4,nuvL='ff9a60',nuvS='3a1444',nebula=[('6a2ab0',1.5,.5)],planeta=[(150,34,9,'b07ad8','e8c8ff')],seed=41),
 'RioAB':dict(topo='0e1c5c',meio='2c4690',hor='c07898',chao='2a3058',lua=(30,40,5),nuvL='8088c0',nuvS='1c2654',seed=43,**N),
 'RioLava':dict(topo='280a10',meio='7a2418',hor='ff9a40',chao='6a2010',sol=1,solCor='ffa050',nuv=.65,nuvL='ff9050',nuvS='34101a',seed=45),
 'TemploAura':dict(topo='4a7ad0',meio='a8b8e0',hor='ffe0a8',chao='d8b480',sol=1,solCor='ffe8b0',nuv=.5,nuvL='fff4dc',nuvS='b098b0',seed=47),
}
# céus das CONDIÇÕES (hora do dia e chuva escolhidas pelo jogador): python3 ceus.py HORAS -> Resources/ITM_Teste/ceu_*.png
HORAS=dict(
 dia=dict(topo='1f5cc0',meio='62a4ea',hor='d8ecfb',chao='b8ccd8',sol=(50,-30),solCor='fff6dc',nuv=.5,nuvL='ffffff',nuvS='94aacb',seed=61),
 tarde=dict(topo='2e3a86',meio='a0609a',hor='ffa050',chao='a06048',sol=(9,-70),solCor='ffb060',solTam=3.2,nuv=.52,nuvL='ffc890',nuvS='70406e',seed=63),
 noite=dict(topo='0a1440',meio='1c3070',hor='44589c',chao='18204a',lua=(35,230,5),nuvL='6478b4',nuvS='121c46',seed=65,**N),
 chuva=dict(topo='4c5868',meio='76828f',hor='a8b2bc',chao='7c868f',nuv=1.15,nuvL='b4bec8',nuvS='566272',seed=67,altN=1.3),
 chuvanoite=dict(topo='0c1222',meio='182238',hor='2c3a58',chao='141a2c',nuv=1.1,nuvL='38465f',nuvS='0c1220',seed=69,altN=1.3))
if __name__=='__main__' and sys.argv[1:]==['HORAS']:
    for m,k in HORAS.items(): ceu(m,**k); os.replace(f'{R}/Assets/Textures/Ceus/ceu_{m}.png',f'{R}/Assets/ITM_Jogo/Resources/ITM_Teste/ceu_{m}.png')
    cv2.imwrite('/tmp/horas.jpg',np.vstack([cv2.resize(cv2.imread(f'{R}/Assets/ITM_Jogo/Resources/ITM_Teste/ceu_{m}.png')[:640],(1024,320)) for m in HORAS])); sys.exit()
if __name__=='__main__':
    q=sys.argv[1:] or list(T); mini=[]
    for m in q:
        k=dict(T[m]); 
        if k.get('sol'): k['sol']=solde(m)
        I=ceu(m,**k); mini.append(cv2.putText(cv2.resize((np.clip(I,0,1)*255).astype(np.uint8)[:640,:,::-1],(512,160)),m,(6,150),0,.5,(255,255,255),1))
    while len(mini)%3: mini.append(mini[0]*0)
    cv2.imwrite('/tmp/ceus.jpg',np.vstack([np.hstack(mini[i:i+3]) for i in range(0,len(mini),3)]))
