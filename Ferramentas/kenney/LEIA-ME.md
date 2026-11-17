# Recursos do Kenney (CC0) — v0.9t

Tudo o que vem do Kenney (kenney.nl) é **CC0 / domínio público**: pode usar-se em qualquer projeto, sem crédito obrigatório
(fica aqui o crédito na mesma: *assets by Kenney, www.kenney.nl*).

Fonte usada: espelho no GitHub com os ficheiros extraídos dos packs (`git clone --filter=blob:none --no-checkout
https://github.com/ETdoFresh/kenney.nl` + `git sparse-checkout set <pack>/*`), em `/home/claude/ext/ken`.

| Script | O que faz |
|---|---|
| `kn.py` | `animated-characters-2/Model/characterMedium.fbx` → braços para baixo → partes rígidas `kn_<parte>.bytes` (Resources/ITM_Teste) + `kn_info.json` (pivôs) |
| `skins.py` | as 5 peles das personagens de teste (`kn_pele_<id>.png`), recolorindo as peles CC0 do Kenney por zona e cor |
| `render_kn.py` | pré-visualização das personagens (Blender) |
| `kr.py` | props do Racing Kit (`kenney_racingkit2`) → `kr_<nome>.bytes` (submalhas por cor `c_rrggbb` / textura `t_<nome>`) |
| `ver_kr.py` | pré-visualização dos props |
| `decor_corrida.py` | põe os props nos JSON dos mapas (pórtico de luzes, bandeiras, bancadas, boxes, faixas, outdoors ITM...). Correr DEPOIS dos geradores dos mapas |

No jogo: `ITMKenney.cs` (personagens de teste, CTRL+SHIFT+ALT+N) e `ITMDecorGenerico.PropKenney` (objeto `g_kr:<nome>` dos mapas).
