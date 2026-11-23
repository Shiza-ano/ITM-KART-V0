# Vídeo do YouTube (técnica URP) — resumo e o que serve ao ITM Kart

Ficheiro que o Augusto mandou: `videoplayback (1).mp4` (22 min, 640x360). Vi 24 imagens espalhadas pelo vídeo
(não ouvi o som), por isso o resumo é pelos capítulos que aparecem no ecrã.

## O que o vídeo explica (capítulos)
1. **Modeling** — nível de detalhe (LOD): modelos mais simples ao longe.
2. **Materials** — onde arranjar texturas (encontrar / digitalizar / fazer), montar os mapas PBR (cor, normal,
   rugosidade, AO) no Blender com o Node Wrangler e levar para o Unity; **otimizar o tamanho** (exemplo: 3500 MB de
   texturas); **trim sheets** (uma textura com várias tiras de acabamento → "tudo num só material");
   **channel packing** (3 mapas em preto e branco guardados nos canais R, G e B de uma só imagem);
   **ambient occlusion** (cantos e reentrâncias mais escuros).
3. **Lighting** — como os jogos tratam a luz; os *render pipelines*; luz em tempo real vs. **luz cozinhada (baked)**
   vs. **mista**; **reflection probes** (reflexos do cenário); **light probes** (luz cozinhada a chegar aos objetos que
   se mexem).
4. **Innovation** — ray tracing e path tracing, com uma tabela a comparar lightmaps, probe volumes, ray tracing e
   path tracing (desempenho, qualidade e que pipelines suportam).

## O que aproveitar no ITM Kart (URP, Unity 6.3) — por ordem de ganho
O jogo é "toon" (desenho animado), por isso não vale a pena ir para o realismo total; vale a pena roubar as técnicas
que dão profundidade sem perder o estilo:

| Técnica do vídeo | Como fica no ITM Kart | Custo |
|---|---|---|
| Luz cozinhada + light probes | No Unity 6 o URP tem **Adaptive Probe Volumes (APV)**: cozinha a luz indireta do mapa e ela chega aos karts e pilotos. Os cantos das casas e túneis deixam de ter o mesmo cinzento em todo o lado. | Só tempo de "bake" no Editor; no jogo é quase grátis |
| Reflection probes | 1 probe por zona do mapa: o kart **dourado/cromado** passa a refletir o céu e as casas do próprio mapa (hoje o `ITM_Toon` finge o reflexo com um céu genérico). | Baixo (probes cozinhadas) |
| Ambient occlusion | Ligar o **SSAO** do URP no renderer (o `ITM_Toon` já tem o passe DepthNormals que o SSAO precisa). Intensidade baixa (0,3–0,5) para não sujar o estilo. | Médio (pós-processamento) |
| LOD | Props repetidos (casas, árvores, carros parados) com 2 níveis. Ajuda nos mapas grandes (Rio, Porto). | Baixo |
| Trim sheets + channel packing | Para as texturas novas dos mapas: menos materiais = menos *draw calls* e menos memória (importante para a versão de browser). | Só trabalho de arte |
| Ray/path tracing | **Não** — não existe no URP e não serve ao estilo nem ao browser. | — |

Coisas novas do Unity 6 URP que encaixam: **GPU Resident Drawer** (desenha milhares de props iguais com pouco CPU;
pede o renderer em Forward+) e **STP** (sobe a resolução com pouca perda — bom para PCs fracos da escola).

Proposta: fazer isto num bloco próprio da V2 **depois** de o projeto abrir sem erros no 6.3 (primeiro um mapa de
teste, com fotos antes/depois, e só depois os outros).
