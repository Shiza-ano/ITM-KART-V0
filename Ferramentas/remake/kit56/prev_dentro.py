"""python3 prev_dentro.py peca x,y,z ax,ay,az saida.jpg — vê uma peça por dentro (chão e paredes de apoio)"""
import sys,cv2; from prev56 import *
def dentro(n,p,a,out,par='c_d8cdb8',chao='c_a8a49c'):
    limpa(); MT.clear(); ML.clear(); poe(malha(n),(0,0,0))
    for c,t,m in(((0,-.05,0),(44,.1,30),chao),((0,4.5,-15.05),(44,9,.1),par),((0,4.5,15.05),(44,9,.1),par),((-22.05,4.5,0),(.1,9,30),par),((22.05,4.5,0),(.1,9,30),par),((0,9.1,0),(44,.1,30),'c_3a3e46')):
        g=bpy.data.meshes.new('g'); w,h,d=[q/2 for q in t]; V=[(sx*w+c[0],sy*h+c[1],sz*d+c[2]) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)]; g.from_pydata(B(np.array(V)).tolist(),[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); g.materials.append(material(m)); bpy.context.scene.collection.objects.link(bpy.data.objects.new('g',g))
    luz('int'); 
    for x in(-14,-5,5,14):
        for z in(-12,-3,7): l=bpy.data.lights.new('l','POINT'); l.energy=260; l.color=(1,.87,.7); l.shadow_soft_size=.4; o=bpy.data.objects.new('l',l); o.location=(-x,z,7.6 if z>-10 else 8.0); bpy.context.scene.collection.objects.link(o)
    camara(p,a,22); sc=bpy.context.scene; sc.render.resolution_x=960; sc.render.resolution_y=540; sc.render.filepath='/tmp/_d.jpg'; bpy.ops.render.render(write_still=True); return cv2.flip(cv2.imread('/tmp/_d.jpg'),1)
if __name__=='__main__':
    A_=[dentro(n,(9,3.2,12),(-5,3.6,-12),None,p,c) for n,p,c in(('ge_loft','c_e4dac4','c_a8a49c'),('ge_tijolo','f_k5_tijolo','c_d8d0c0'),('ge_show','c_24304a','c_e4e6ea'))]; cv2.imwrite('/tmp/ge.jpg',np.vstack(A_))
