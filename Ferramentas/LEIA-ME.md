# Ferramentas (fora do Unity)

Scripts Python que geram código C# do jogo. O Unity ignora esta pasta.

- `personagens_extra.py` → `ITMElencoExtra.cs` + `ITMMateriaisExtra.cs` (16. MJC e 17. Francesinha, mesmo esqueleto dos emotes)
- `carros_especiais.py` → `ITMKartsEspeciaisDados.cs` (carros Fúria e Tacho)
- `verificar.py` → verifica a sintaxe de todos os scripts C# (`pip install tree-sitter tree-sitter-c-sharp`)
- `elenco_json.py`, `emotes_js.py` e `previsualizacao/` → pré-visualização em three.js (servidor http na pasta acima do projeto, `npm i three@0.160.0` em `prev/`)
- `mapas_base.py` + `mapas_novos.py` → os 16 mapas novos (`Assets/ITM_Jogo/Editor/Mapas/*.json` e `.bytes`); `python3 mapas_novos.py natal` refaz só um
- `texturas.py` → texturas novas dos mapas (neve, lava, metal, pedra...)
- `previsualizacao/mapa.html`, `todos.py`, `fotos.py` → vistas dos mapas e fotos do menu

## Verificar a compilação sem abrir o Unity (evitar o safe mode)

`bash Ferramentas/compilacao/compilar.sh` compila todos os scripts de jogo (ITM_Jogo e ITM_Personagens, sem os de Editor)
contra uma versão mínima da API do Unity (`UnityStub.cs`) com o `mcs`. Se não aparecer nenhuma linha `error`, compila.
Se um script novo usar uma parte do Unity que ainda não está no stub, acrescenta-se lá (só a assinatura).

## v0.9n
- `estilo_novo/mapas_ab.py` (+ `ab_comum.py`) → os 4 mapas de ponto A a B novos (PortoAB, RioAB, MonacoAB, CanyonAB): 3,5 km a descer,
  mesmos obstáculos da DESCIDA (agora MONTES VERDES). `python3 Ferramentas/estilo_novo/mapas_ab.py porto` refaz só um.
  No Unity: ITM > Jogo > 2b (só os mapas novos ou alterados).
- `personagens_hd.py` → `ITMElencoHD.cs` + `ITMMateriaisHD.cs` (personagens HD; ligam com CTRL+SHIFT+ALT+H ou ADMIN > EXTRAS).
- v0.9o: o MONTES VERDES (ITM_Descida) passou para `mapas_ab.py montes` (o `mapa_descida.py` saiu). Os 5 mapas A-B têm
  3 saltos (lombas), atalhos só com turbo (voo por cima dos ganchos ou caminho de terra por dentro das curvas em U),
  obstáculos próprios de cada mapa, TNT e cenário junto à estrada.
