# Definições dos karts gerados por IA (GLB do TRELLIS) para preparar_glb.py. Medidas em cm, no espaço do kart já
# virado (frente em +Y), com 210 cm de comprimento e o chão em z = 0; o lado esquerdo é x negativo.
#   rodar  : graus à volta de Z para a frente ficar em +Y
#   rodas  : (y do centro, raio, x da face de fora, largura) da roda da frente e da de trás (lado esquerdo)
#   cortes : caixas (|x| máx, y0, y1, z0, z1) com peças mal feitas pela IA, apagadas (entram as nossas em "pecas")
#   emb    : (y, z, tamanho) do emblema ITM dos lados
#   chao   : o GLB traz uma placa de chão por baixo
def vol(y, z):
    """troca o volante da IA (mal feito) pelo nosso: caixa a apagar + peça nova"""
    return dict(cortes=[(13, y - 9, y + 9, z - 11, z + 11)], pecas=lambda kg, M, P: kg.volante(M, P, y, z))

CONFIG = {
    'coroa': dict(glb='sample1.glb', rodar=180, rodas=[(52.5, 19, -51, 21), (-55, 21, -52, 24)], **vol(20, 57)),
    'taco': dict(glb='taco.glb', rodar=90, rodas=[(60, 18.5, -50, 20), (-50, 21, -51, 22)]),
    'dragao': dict(glb='drac.glb', rodar=180, rodas=[(48.5, 17, -44, 19), (-48.5, 18.5, -46, 21)], emb=(-5, 24, 16),
                   cortes=[(19, 18, 42, 36, 64), (16, -40, 6, 21, 60)], banco=(-12, 18),
                   pecas=lambda kg, M, P: (kg.banco(M, P, -12, 18, larg=30), kg.volante(M, P, 28, 50))),
    'pizza': dict(glb='pizza.glb', rodar=180, rodas=[(42.5, 17, -45, 20), (-52.5, 19.5, -46, 22)]),
    'ninja': dict(glb='ninja.glb', rodar=180, rodas=[(52.5, 20, -55, 22), (-62.5, 21, -56, 24)], **vol(45, 70)),
    'brinquedo': dict(glb='bode.glb', rodar=180, rodas=[(26.5, 26, -54, 21), (-62.5, 29, -55, 24)], roda='velha'),   # v0.9h: volta a ser o da IA
    'ciber': dict(glb='ciber.glb', rodar=180, rodas=[(67.5, 15.5, -41, 16), (-22.5, 16, -42, 18)], **vol(60, 45),
                  encolher=((60, -120, 10, 38, 80), (0, -30, 38), 0.55)),
    'banana': dict(glb='banana.glb', rodar=90, rodas=[(40, 14.5, -41, 15), (-62.5, 19, -42, 17)], **vol(17.5, 47.5)),
    'nuvem': dict(glb='nuvem.glb', rodar=180, rodas=[(45, 16, -39, 15), (-47.5, 19, -40, 17)]),
    'trono': dict(glb='trono.glb', rodar=-108, simetria=False, rodas=[(40, 22, -67, 22), (-67.5, 25, -68, 26)], **vol(27.5, 75)),
    'jdm': dict(glb='sample2.glb', rodar=180, chao=True, rodas=[(52.5, 21, -51, 21), (-62.5, 21, -51, 22)],
                cortes=[(48, -58, 34, 47, 95)],          # sem a cabine (não havia onde sentar): descapotável com banco e volante nossos
                pecas=lambda kg, M, P: (P(kg.caixa((0, -12, 40), (82, 92, 4), 1.5), M['PRETO']),     # chão do habitáculo (fecha o corte)
                                        kg.banco(M, P, -24, 45.5, larg=40), kg.volante(M, P, 12, 62))),
    'broca': dict(glb='broca.glb', rodar=180),                       # esquis à frente e lagartas atrás: sem rodas nossas
    'pesadelo': dict(glb='pesadelo.glb', rodar=180, rodas=[(55, 18, -45, 20), (-60, 19.5, -46, 21)]),
}
