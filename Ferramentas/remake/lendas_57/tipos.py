"""tipo de material (número que o ITM_Vivo.shader usa) por nome; ESP = exceções de cada kart; por nível: L1 cartão, L2 chapa, L3 tinta gasta, L4 e L5 tal como são"""
G=dict(corpo=1,det=1,escuro=1,branco=1,vermelho=1,azul=1,rosa=1,turquesa=1,laranja=1,laranja_esc=1,preto_brilho=1,laca=1,creme=1,bordeaux=1,amar_el=1,azul_s=1,verde_s=1,turq=1,mostarda=1,bico=1,blind_clara=1,oxi=1,am_carn=8,az_carn=8,br_carn=8,lr_carn=8,rs_carn=8,vd_carn=8,
 ouro=4,cromo=5,jante=5,aco=5,aco_escuro=5,metal=5,travao=5,cobre=5,inox=5,espelho=5,carbono=6,couro=7,cabedal=7,pele_tambor=7,banco=8,lona=8,lencol=8,veludo=9,veludo_roxo=9,veludo_roxo2=9,pneu=10,preto=11,fenda=11,louca=11,pato=11,ardosia=11,ferrugem=14,chapa=16,
 palha=13,corda=13,madeira=3,madeira_esc=3,pelo=15,osso=12,osso2=12,cartao=17,camo=18,pao=19,tortilha=19,tortilha_esc=19,carne=19,salsicha=19,alface=20,pimento=20,talo=20,mancha=20,polpa=20,rocha=21,rocha2=21,pedra=21,basalto=1,neve=22,sal=22,gelo=0)
ESP=dict(jdm=dict(corpo=2,preto_brilho=6),colegio=dict(preto_brilho=6),trono=dict(det=4,branco=15,carbono=11),diligencia=dict(corpo=3,escuro=3,det=4,branco=12,louca=12,carbono=14,tortilha=3),treno=dict(tortilha=3,cartao=3),coroa=dict(preto_brilho=6,det=4),nave=dict(corpo=5,preto_brilho=6),fusca=dict(),
 banana=dict(corpo=20,escuro=20),rabelo=dict(corpo=3,escuro=3,det=8),pizza=dict(corpo=19),taco=dict(corpo=19),tanque=dict(corpo=18,det=18,escuro=18,verde=18),trex=dict(corpo=12),sombras=dict(corpo=21,escuro=21))
def tipo(k,n,muda='',novo57=False):
    n=n.split('.')[0]; t=ESP.get(k,{}).get(n,G.get(n,3 if n.startswith('madeira') else 0)) if novo57 or k not in('jdm','colegio','diligencia','trono') else ({'diligencia':dict(corpo=3,escuro=3,det=4),'trono':dict(det=4)}.get(k,{}).get(n,G.get(n,0)))
    if muda=='cartao': return 17
    if muda=='lata': return 16
    if muda=='velho': return {3:3,8:8,7:7,9:8,13:13}.get(t,14)
    if muda=='gasto' and t in(1,2,18): return 18
    return t
