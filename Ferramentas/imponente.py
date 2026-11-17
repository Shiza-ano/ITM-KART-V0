# v0.9q ESPECTRO IMPONENTE a sério: peças novas por cima do modelo do Espectro (antes só brilhava mais).
#   asas de sombra com lâminas a brilhar · ombreiras gigantes com espigões · lâminas de cristal nos antebraços ·
#   núcleo no peito · capa comprida rasgada · gola de espigões · coroa de cristais a flutuar · halo de runas · 3.º olho
# Escreve Assets/ITM_Jogo/Scripts/ITMImponente.cs (o jogo) e Ferramentas/previsualizacao/imponente.json (pré-visualização).
# Os materiais imp_* estão em personagens_lote3.py (MATS). Uso: python3 Ferramentas/imponente.py
import json, math, os
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
P = []   # (osso, nome, forma, pos, rot, esc, mat, param)


def p(osso, nome, forma, pos, rot, esc, mat, param=0.0): P.append((osso, nome, forma, pos, rot, esc, mat, param))


O, C, B, K, N = 'imp_obsidiana', 'imp_capa', 'imp_brilho', 'imp_cristal', 'imp_nucleo'
# ---- tronco: núcleo, asas, capa, gola
p('Tronco', 'ImpNucleo', 'Esfera', (0, 0.23, 0.2), (0, 0, 0), (0.17, 0.17, 0.1), N)
p('Tronco', 'ImpNucleoAnel', 'Cilindro', (0, 0.23, 0.19), (90, 0, 0), (0.3, 0.008, 0.3), B)
for s, l in ((-1, 'E'), (1, 'D')):
    for k in range(3):
        ang = 16 + k * 21
        alto = 1.2 - k * 0.2
        p('Tronco', 'ImpAsa%d%s' % (k, l), 'Cone', (s * 0.12, 0.3 - k * 0.04, -0.24), (-30, 0, -s * ang), (0.3, alto, 0.035), O)
        p('Tronco', 'ImpAsaLuz%d%s' % (k, l), 'Cone', (s * 0.12, 0.3 - k * 0.04, -0.235), (-28, 0, -s * ang), (0.06, alto * 0.94, 0.04), B)
    p('Tronco', 'ImpAsaRaiz' + l, 'Esfera', (s * 0.12, 0.3, -0.24), (0, 0, 0), (0.14, 0.14, 0.1), O)
p('Tronco', 'ImpCapa', 'CaixaRedonda', (0, -0.2, -0.27), (6, 0, 0), (0.72, 1.1, 0.04), C, 0.3)
p('Tronco', 'ImpCapaLuz', 'CaixaRedonda', (0, -0.68, -0.31), (6, 0, 0), (0.7, 0.025, 0.035), B, 0.5)
for k in range(7):
    p('Tronco', 'ImpCapaPonta%d' % k, 'Cone', (-0.3 + k * 0.1, -0.72, -0.32), (186, 0, 0), (0.11, 0.2 + 0.1 * (k % 2), 0.035), C)
for k in range(5):
    p('Tronco', 'ImpGola%d' % k, 'Cone', ((k - 2) * 0.1, 0.4, -0.13), (-35, 0, (k - 2) * -16), (0.07, 0.26 - abs(k - 2) * 0.04, 0.07), O)
# ---- cabeça: coroa a flutuar, halo de runas, 3.º olho
p('Cabeca', 'ImpCoroaAnel', 'Cilindro', (0, 0.86, 0), (0, 0, 0), (0.52, 0.015, 0.46), B)
for k in range(7):
    a = (k - 3) * 0.42
    p('Cabeca', 'ImpCoroa%d' % k, 'Cone', (math.sin(a) * 0.25, 0.87, math.cos(a) * 0.2 - 0.02), (0, 0, -(k - 3) * 6), (0.07, 0.34 - abs(k - 3) * 0.05, 0.07), K)
for k in range(12):
    a = k * math.pi * 2 / 12
    p('Cabeca', 'ImpHalo%d' % k, 'Esfera', (math.cos(a) * 0.55, 0.45 + math.sin(a) * 0.55, -0.34), (0, 0, 0), (0.07, 0.07, 0.04), B)
p('Cabeca', 'ImpOlho3', 'Esfera', (0, 0.49, 0.335), (0, 0, 0), (0.07, 0.1, 0.03), N)
# ---- braços: ombreiras gigantes, manoplas e lâminas
for s, l in ((-1, 'E'), (1, 'D')):
    p('Braco' + l, 'ImpOmbreira' + l, 'Esfera', (s * 0.04, 0.04, 0), (0, 0, 0), (0.36, 0.27, 0.36), O)
    p('Braco' + l, 'ImpOmbreiraLuz' + l, 'Cilindro', (s * 0.04, -0.03, 0), (0, 0, 0), (0.37, 0.012, 0.37), B)
    for k in range(4):
        p('Braco' + l, 'ImpOmbroEsp%d%s' % (k, l), 'Cone', (s * 0.1, 0.1, -0.11 + k * 0.075), (0, 0, -s * (18 + k * 12)), (0.075, 0.32 - k * 0.05, 0.075), O)
    p('Antebraco' + l, 'ImpManopla' + l, 'Cilindro', (0, -0.08, 0), (0, 0, 0), (0.21, 0.07, 0.21), O)
    p('Antebraco' + l, 'ImpLamina' + l, 'Cone', (s * 0.1, -0.02, 0), (0, 0, 180 + s * 8), (0.07, 0.46, 0.025), K)
# ---- joelhos
for l in 'ED':
    p('Canela' + l, 'ImpJoelho' + l, 'Cone', (0, 0.0, 0.1), (70, 0, 0), (0.075, 0.18, 0.075), K)


def f(v):
    s = ('%.4f' % v).rstrip('0').rstrip('.')
    return (s if s not in ('-0', '') else '0') + 'f'


cs = ['// GERADO por Ferramentas/imponente.py — não editar à mão.',
      '// v0.9q ESPECTRO IMPONENTE: peças novas por cima do modelo (asas, ombreiras, lâminas, coroa, halo, capa, núcleo).',
      'using System.Collections.Generic;', 'using ITMPersonagens;', 'using UnityEngine;', '', 'namespace ITMJogo', '{',
      '    public static class ITMImponente', '    {',
      '        public static void Montar(GameObject go)',
      '        {',
      '            if (go == null || go.transform.Find("ImpFeito") != null) return;',
      '            new GameObject("ImpFeito").transform.SetParent(go.transform, false);',
      '            var ossos = new Dictionary<string, Transform>();',
      '            foreach (var t in go.GetComponentsInChildren<Transform>(true)) if (!ossos.ContainsKey(t.name)) ossos[t.name] = t;',
      '            System.Action<string, string, Forma, float, float, float, float, float, float, float, float, float, string, float> P = (o, n, fo, px, py, pz, rx, ry, rz, sx, sy, sz, m, pa) =>',
      '            {',
      '                Transform pai; if (!ossos.TryGetValue(o, out pai)) return;',
      '                ITMKit.Parte(pai, n, fo, px, py, pz, rx, ry, rz, sx, sy, sz, m, pa);',
      '            };']
for (o, n, fo, pos, rot, esc, m, pa) in P:
    cs.append('            P("%s", "%s", Forma.%s, %s, "%s", %s);' % (o, n, fo, ', '.join(f(x) for x in tuple(pos) + tuple(rot) + tuple(esc)), m, f(pa)))
cs += ['        }', '    }', '}', '']
open(os.path.join(RAIZ, 'Assets/ITM_Jogo/Scripts/ITMImponente.cs'), 'w').write('\n'.join(cs))
json.dump([dict(osso=o, nome=n, forma=fo, pos=pos, rot=rot, esc=esc, mat=m, param=pa) for (o, n, fo, pos, rot, esc, m, pa) in P],
          open(os.path.join(RAIZ, 'Ferramentas/previsualizacao/imponente.json'), 'w'))
print(len(P), 'peças do Imponente')
