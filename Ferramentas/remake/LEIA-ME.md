# Remake: recursos do Poly Haven (CC0)

Origem: ramo `recursos` do repositório Shiza-ano/ITM-KART-REMAKE (`texturas_polyhaven/` e `ceus/`).

| Script | O que faz |
|---|---|
| `texturas.py` | Extrai os mapas, baixa para 2K (1K nos props pequenos: barril, seixo, arbustos, suculentas), converte o normal `nor_gl` (OpenGL, o do Unity), faz `_MetalSmooth.png` (R = metálico, A = suavidade = 1 − rugosidade) e `_Height.png` (1K). |
| `fbx.py` | Exporta cada modelo/variante do `.blend` para `Assets/Models/<nome>/<variante>.fbx`, com os LODs (`_LOD0`…`_LOD3`) para o Unity criar o LODGroup. |
| `unity_meta.py` | Escreve os `.meta` das texturas (normal marcado como Normal Map, máscaras sem sRGB, tamanho máximo), os materiais URP Lit `Assets/Materials/Remake/M_*.mat` e os `.meta` dos FBX que ligam os materiais do `.blend` aos nossos. |
| `preview.py` | Render de verificação no Blender (Cycles) com os mesmos mapas e o céu HDRI. |

Tiling dos chãos = 1 / tamanho real da textura em metros (asfalto 3 m → 0,3333), para malhas com **UV em metros**,
que é como as pistas do remake são geradas. Os prefabs e os céus são criados pelo `Assets/ITM_Remake/Editor/ITMRemakeRecursos.cs`
quando o projeto abre (ou em **ITM > Remake > Preparar recursos**).
