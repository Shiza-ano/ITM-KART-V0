# Dragão (IA): o volante e o banco do modelo da IA estavam mal feitos -> apagam-se e entram os nossos.
# Medidas em cm (vistas de lado/cima do preparar_glb.py): volante em y ~30, z ~48; banco entre y +6 e -40.
CORTES = [
    (19, 18, 42, 36, 64),     # volante e ponta da coluna: |x| <= 19, y 18..42, z 36..64
    (16, -40, 6, 21, 60),     # banco: |x| <= 16, y -40..6, z 21..60
]
def pecas(kg, M, P):
    kg.banco(M, P, -12, 18, larg=30)
    kg.volante(M, P, 28, 50)
