# Ferramentas (fora do Unity)

Scripts Python que geram código C# do jogo. O Unity ignora esta pasta.

- `personagens_extra.py` → `ITMElencoExtra.cs` + `ITMMateriaisExtra.cs` (16. MJC e 17. Francesinha, mesmo esqueleto dos emotes)
- `carros_especiais.py` → `ITMKartsEspeciaisDados.cs` (carros Fúria e Tacho)
- `verificar.py` → verifica a sintaxe de todos os scripts C# (`pip install tree-sitter tree-sitter-c-sharp`)
- `elenco_json.py`, `emotes_js.py` e `previsualizacao/` → pré-visualização em three.js (servidor http na pasta acima do projeto, `npm i three@0.160.0` em `prev/`)
