"""Os dois grupos da pausa (vilões à esquerda, heróis à direita) em azul, com fundo transparente: ITM_UI/Fundos/pausa_e.png e pausa_d.png"""
import sys,os; sys.argv=['x']; src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'cena.py')).read(); exec(src[:src.index('for id in map(int,sys.argv[1:]):')])
from mathutils import Matrix
bpy.data.objects.remove(bpy.data.objects['chao']); sc.render.film_transparent=True; sc.render.image_settings.color_mode='RGBA'; sc.cycles.samples=24; sc.render.resolution_x=sc.render.resolution_y=1000; sc.cycles.max_bounces=3
for o in [o for o in sc.objects if o.type=='LIGHT']: bpy.data.objects.remove(o)
area((-3,4,3),(0,0,1),2,330,(.55,.78,1)); area((3.4,1.5,2.4),(0,0,1),1.6,260,(.3,.6,1)); area((-3.4,-1.5,2.6),(0,0,1),1.6,420,(.35,.85,1)); w.node_tree.nodes['Background'].inputs[0].default_value=(.12,.25,.6,1); w.node_tree.nodes['Background'].inputs[1].default_value=.6
# id, x, y (profundidade), z, tamanho, rumo
V=dict(e=[(13,-.05,.55,-.55,1.0,-30),(21,.55,-.35,-.05,1.05,-25),(26,-.62,-.3,-.1,.95,-35),(2,.0,-1.0,.42,1.0,-25),(9,-.75,.75,-.95,.9,-35)],d=[(12,.05,.55,-.5,1.0,30),(0,-.55,-.3,-.08,1.0,25),(1,.62,-.35,-.02,1.0,35),(5,.02,-1.0,.40,1.0,25),(29,.78,.75,-.95,.95,35)])
OUT='/home/claude/itm-kart-v0/Assets/ITM_Jogo/Resources/ITM_UI/Fundos/'
from PIL import Image
for lado,L in V.items():
    objs=[]
    for id,x,y,z,s,r in L:
        d=pickle.load(open(D+f'{id}.pkl','rb')); E=bpy.data.objects.new('E',None); sc.collection.objects.link(E); FR=[p for p in d['orig'] if p['f']!='Quad' and p['g'].startswith('Tronco') and p['s'][0]*p['s'][1]>.004]; PAN=[p['pan'] for p in d['todas'] if 'pan' in p]
        for m in d['malhas']: objeto(m['nome'],m['v'],m['t'],m['c'],material('N_'+m['mat'],**MATS[m['mat']]),E,tris=m['tris'])
        pecas(E,d['orig'],next((m['v'] for m in d['malhas'] if m['nome']=='Tronco'),None)); E.location=(-x,y,z); E.scale=(s,s,s); E.rotation_euler=(0,0,math.radians(-r)); objs.append(E)
    loc=Vector((0,5.2,1.05)); co.location=loc; co.rotation_euler=(Vector((0,0,1.12))-loc).to_track_quat('-Z','Y').to_euler(); cam.lens=62
    sc.render.filepath='/tmp/g.png'; bpy.ops.render.render(write_still=True); im=np.array(Image.open('/tmp/g.png').convert('RGBA')).astype(float); h=im.shape[0]; yy=np.linspace(0,1,h)[:,None]; im[...,3]*=np.clip((1-yy)/.28,0,1)
    Image.fromarray(im.astype('uint8')).resize((900,900),Image.LANCZOS).save(OUT+f'pausa_{lado}.png')
    for E in objs:
        for o in list(E.children): bpy.data.objects.remove(o)
        bpy.data.objects.remove(E)
