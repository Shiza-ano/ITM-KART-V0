# ITM Kart — guia rápido para sessões novas

Jogo de karts escolar (curso de ITM do Colégio de Gaia). Dono: Augusto.
**Ramos**: `main` = V1 (Unity 2022.3, URP 14) · `v2-unity6` = V2 (Unity 6.3 = 6000.3.29f1, URP 17). Ver `V2/LEIA-ME.md`.
`remake` = o REMAKE (Unity 6.3): guia, decisões e o que falta em `REMAKE/LEIA-ME.md` (substitui a antiga bíblia).
`online` = V2.2 com o modo JOGAR COM AMIGOS (Netcode for GameObjects 2.11.2 + Multiplayer Services 2.5.0; ver `ONLINE_LEIA-ME.md`;
scripts em `Scripts/Online/`; stubs em `Ferramentas/compilacao/NetcodeStub.cs`). Tudo o que mexe no jogo normal está atrás de `ITMOnline.EmCorrida`.
Na V2: usar `linearVelocity`, `FindFirstObjectByType`/`FindObjectsByType`, `PhysicsMaterial`; os bots são o `KartAgent` novo (sem ML-Agents).
Escrever sempre em **português de Portugal (PT-PT)** e explicar com **números concretos** (ex.: "141 km/h contra 139", não "mais rápido").
Mais detalhe sobre as ferramentas em `Ferramentas/LEIA-ME.md` (só abrir se for preciso).
Tarefas e estado do trabalho a partir de 21/11/2026: `NovodeChats.md` (ler e atualizar).

## Regra n.º 1: nada que ponha o Unity em modo seguro
- Depois de QUALQUER mudança em C#: `bash Ferramentas/compilacao/compilar.sh` (sem linhas `error` = compila) e
  `python3 Ferramentas/verificar.py` (tem de dar `0 erros`).
- Se o código usar uma API do Unity que falte nos stubs, acrescentar só a assinatura (com o nome REAL do Unity) em
  `Ferramentas/compilacao/UnityStub.cs` (ou `KartStub.cs` / `EditorStub.cs`).

REMAKE (22/12): tudo o que é novo está resumido nos pontos 37 a 39 de `NovodeChats.md` (kit 5.6, personagens, karts, menu, galpão, obras, loja). Ler antes de mexer.

## Fechar cada tarefa
```
git add -A && git commit -m "v0.9x: <o que mudou, em PT-PT>" && git pull --rebase -q && git push && git status -sb
```
A mensagem do commit acaba com as linhas de atribuição que o sistema indicar (Co-Authored-By / Claude-Session).
No fim, dizer ao Augusto o que testar e se tem de correr no Unity: **ITM > Jogo > 2b** (refaz mapas cujo JSON mudou)
e **6. Tirar fotos dos mapas** (se mudou cenário de um mapa com foto).

## Decisões em vigor
- v0.9v: banda sonora, efeitos e vozes já estão no jogo (`ITMMusica`, `ITMSons`, `ITMVozes`; ver `Ferramentas/sons/`).
  O som do motor e o online continuam para o fim.
- O estilo "Paulo suave" foi rejeitado — não voltar a ele.
- Semáforo (21/12): o MESMO em todos os mapas e modos — 0,7 s por luz, cartões 4,4 s.
- Super Saco e modo Eliminação foram removidos de vez (o valor do enum `SuperSaco` fica, para não estragar saves).
- Manter TODOS os comandos de ADMIN (`ITMAdmin.cs`).
- O Canyon é faroeste: sem props de circuito do Kenney (boxes, torres de faixas).
- O Augusto deu liberdade para melhorias visuais, mas quer que lhe digam depois o que foi feito.

## Onde está cada coisa
- `Assets/ITM_Jogo/Scripts/` — jogo (≈180 scripts, prefixo `ITM`). Alguns: `ITMPista` (corrida), `ITMItens` (power-ups
  e pesos do sorteio), `ITMPoderes*` (poderes das personagens), `ITMEmote` + `ITMEmoteFX` (emotes; exclusivos = 100 + id),
  `ITMGaragemTeste` (karts, níveis 1–5 e stats), `ITMObstaculo` (estilos por mapa no dicionário `EstilosAB`),
  `ITMTacasAB` (taças), `ITMMapas` (lista de mapas e fotos), `ITMOito.cs` → `ITMLuz` (pós-processamento/iluminação),
  `ITMDesempenho` (otimizações nas corridas), `ITMMaestria.cs` → `ITMVariantes` (versões prata/ouro/possuído/equipas),
  `ITMVersoes.cs` (aspeto das versões, óculos).
- `Assets/ITM_Personagens/Scripts/` — personagens: `ITMElencoHD.cs` (as que o jogo usa), `ITMKit`, `ITMRig`, `ITMMateriais*.cs`.
- `Assets/ITM_Jogo/Editor/` — construção dos mapas no Editor (`ITMConstrutorMapa`, `ITMDecor*.cs`, `ITMFotosMapas`).
- `Assets/ITM_Jogo/Editor/Mapas/*.json` — os mapas (traçado + objetos `objs`). O 2b refaz um mapa quando o JSON muda.
- `Assets/ITM_Jogo/Resources/` — `ITM_Teste/*.bytes` (malhas "ITM1": karts `kg_<kart>_<nível>`, props `kr_`, carros `kc_`),
  `ITM_UI/` (ícones `Itens/`, cartas, retratos, fotos `Mapas/`). Texturas dos mapas: `Assets/ITM_Jogo/Favela/Texturas/`.
- `Ferramentas/` — geradores em Python (fora do Unity).

## Armadilhas (já custaram tempo)
- `ITMElencoHD.cs` é GERADO por `Ferramentas/personagens_hd.py`. Mudar personagens no dicionário `EXTRA` do .py e
  correr `python3 Ferramentas/personagens_hd.py /home/claude/prev/elenco.json`; editar o .cs à mão perde-se.
  REMAKE (ramo `remake`): as mudanças por personagem estão em `Ferramentas/personagens_remake.py` (executado pelo gerador);
  o gerador avisa "peças soltas" — tem de dar 0 avisos.
- NÃO voltar a correr os geradores de mapas de raiz (`mapa_colgaia.py`, `mapa_rio.py`, `mapas_novos.py`...): os JSON
  atuais têm passos por cima (luz, carros, decoração). As melhorias da v0.9u são scripts que correm POR CIMA do JSON:
  `rio_brasil.py` (Rio + Rio A-B), `porto_ambiente.py`, `colgaia_unificar.py`, `canyon_ambiente.py`,
  `kenney/decor_corrida.py`. Marcam o que põem (`br`, `cg`, `kn`) e tiram-no antes de voltar a pôr.
  Exceção: o `rio_brasil.py` apaga casas para pôr o campinho/botecos e essas não voltam (para recomeçar, repor o JSON do git).
- Objetos `g_*` só rodam no eixo Y (yaw). Peças por cima da estrada têm de ficar a mais de 4,5 m do asfalto, senão
  o construtor tira-as (`InvadePista`).
- Karts: `Ferramentas/estilo_novo/karts_garagem.py` (`ultra` refaz só o Pesadelo LENDA, `--prev pasta` faz imagem).
  Ícones dos power-ups: `Ferramentas/icones_itens3d.py` (Blender, `python3 ... turbo,escudo`).

## Pré-visualizar (opcional — gasta tokens; perguntar se vale a pena)
- Mapas: `cd /home/claude/prev && python3 mapa.py ITM_Favela /tmp/x.png` (não desenha texturas, casas `casa_porto` nem malhas).
- Personagens: `python3 -c "from ver import ver; ver(dict(items=[dict(id=8,t=0.7)]),'/tmp/x.png',900,700)"` em `/home/claude/prev`.
- Se `/home/claude/prev` não existir numa sessão nova, saltar a pré-visualização em vez de a reconstruir.
- Piloto sentado num kart LENDA (PNG transparente, vários ângulos): `Ferramentas/prev_combo/` (copiar para `/home/claude/prev`; `python3 combos.py santos_coroa 35,90 1600`).

## Poupar tokens
- Ler só as partes precisas dos ficheiros (`grep -n` e depois `Read` com offset/limit); não abrir JSONs de mapas inteiros.
- Não ver imagens a não ser que seja preciso para decidir algo.
- Uma sessão por bloco de trabalho; respostas finais curtas.
