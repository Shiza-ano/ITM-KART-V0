# NovodeChats — novas atualizações e tarefas (a partir de 21/11/2026)

Registo das tarefas pedidas pelo Augusto a partir deste chat. Cada sessão nova lê isto depois do `CLAUDE.md`
e atualiza o estado (`[ ]` por fazer, `[x]` feito, `[~]` feito em parte; ver a nota).

## Bloco 1 (v0.9v) — 21/11/2026

- [x] **Dragão Azul**: asas novas (braço, pulso com garra, 4 dedos, 3 membranas em leque com veios + membrana da frente)
      e cabeça melhorada (chifres curvos em 3 cones, barbatanas de lado, ponte do nariz, narinas, língua, presas de
      baixo, bigodes, pálpebras). O corpo ficou igual. Código: `_dragao` em `Ferramentas/personagens_hd.py`.
- [x] **HUD de personagens**: as cartas das versões (prateado, dourado, possuído, equipas) têm agora SEMPRE o fundo e a
      moldura da raridade; só muda a personagem e o selo da versão (`Ferramentas/cartas_3d.py`, cartas refeitas).
- [x] **Kart Taco LENDA**: tortilha dobrada a sério, piloto sentado dentro, recheio, sombreiro, malaguetas-escape, nacho-asa.
- [x] **Kart Pizza LENDA**: refeito de raiz (fatia em camadas, borda, caixa da pizza com a tampa como asa). Já não usa a malha da IA.
- [x] **Personagem Coxinha**: forma de gota, crosta de pão ralado, dentada com frango e catupiry, guardanapo com folhos.
- [x] **Kart JDM LENDA**: refeito de raiz (faróis escamoteáveis, alargadores, asa GT, número 09, escape de titânio). Sem IA.
- [x] **Kart Trono LENDA**: + capa real com arminho, encosto capitonado, volutas, trombetas-escape, cetro, orbe, brasões.
- [x] **Kart Pesadelo LENDA**: refeito do zero como carro-jato preto, comprido e imponente com os detalhes vermelhos.
      Desenho nosso, inspirado no "ar" de carro-jato escuro (não é cópia do Batmóvel, que é um desenho protegido).
- [x] **Kart Coroa LENDA**: refeito de raiz, o mais trabalhado (asa da frente em coroa, louros, halo de ouro, coroa real na asa). Sem IA.
      Os LENDA novos estão em `Ferramentas/estilo_novo/lendas_v09v.py`; Pizza, JDM e Coroa já não têm `ia = true` no `ITMGaragemTeste.cs`.
- [x] **Banda sonora** (zip `ITM_Kart_SoundTracks.zip`):
  - músicas em `Resources/ITM_Musica` (menu, 3 voltas, A-B, "todos" aleatórias; Arena e Rio só com a sua; bosses);
    o `For All Maps(Random)(4.43)` foi cortado e começa aos 4:43 (`todos_3`);
  - efeitos em `Resources/ITM_Sons` (clique, kart partido, 26 power-ups/poderes) e jingles intro/ganhar/perder;
  - vozes em `Resources/ITM_Vozes/<voz>/` (`esc` ao escolher, `cor` ao usar item, `dan` ao ser atingido, `vit` no pódio),
    `ITMVozes.cs`. Versões usam a voz da personagem; skins sem ficheiro usam a do original; quem partilha falas tem
    versão editada (Santos Gym maromba, MECHA robô, Coxinha mais aguda, Magma grave com lava, Dragão celestial, etc.);
    tirados roncos (Hélder, Team Dino) e o pedaço que soava a pássaro no PNG Guy. Ferramentas: `Ferramentas/sons/`.
  - NOTA: isto substitui a decisão antiga "música e sons ficam para o fim". O som do motor continua por fazer.
  - [~] A ligação de cada som de power-up ao item foi escolhida pelo "tipo" de som (o ficheiro não tem nomes); se algum
    não bater certo, troca-se o número no `MAPA` (ver `Ferramentas/sons/LEIA-ME.md`).
- [x] **Fundo do menu principal**: pilotos e karts da arte com o logo + céu com o Magma e o Espectro da outra arte;
      sem o logo (o menu já o desenha); cena a 86% encostada à direita para não ficar debaixo dos botões
      (`Ferramentas/fundo_menu_v09v/`). O `fundo_menu.py` antigo já não deve ser corrido (apagava este).
- [x] **Comentário sobre as raridades**: dado no chat (proposta 5 Comum / 4 Raro / 4 Super Raro / 3 Épico / 3 Mítico /
      3 Lendário / 2 Celestial). Não foi aplicado no jogo — à espera da decisão do Augusto.

## Bloco 2 (v0.9w) — 21/11/2026

- [x] **Interface do menu em PNG com fundo branco** (para desenhar fundos certos): `Ferramentas/fundo_menu_v09v/menu_interface_fundo_branco.png`
      (1920x1080, tirado da captura do Augusto; a captura tinha 1038 px de altura, por isso há 21 px brancos em cima e em baixo).
- [x] **Pesadelo LENDA**: mistura do de agora (carro-jato) com o antigo: as 2 barbatanas passaram a ASAS DE MORCEGO (borda
      de trás recortada, nervuras, aresta em néon e garras nas pontas), chifres nas cápsulas da frente e dentes de metal no nariz.
- [x] **JDM 09 LENDA**: tirada a coroa do capô.
- [x] **Clique dos botões**: desligado (não apagado): `ITMSons.CliqueLigado = false` volta a ligar com `true`.
- [x] **Moedas**: apanhar moedas na corrida já não faz som (`ITMPista`, `ITMFruta`). As moedas da garagem e do espetáculo mantêm o som.
- [x] **Mistura de som**: música a 0,85 (era 0,4); efeitos (deriva, caixas, avisos) a 50%; rolar e motor a 45%.
      Quando o piloto fala a música baixa para 35% e quando ativas um power-up para 40%; volta sozinha depois (`ITMMusica.Abafar`).
- [x] **Pilotos falam mais na corrida**: ao usar item 90% (era 40%), atingido 100% (era 70%), na partida, ao ultrapassar (70%),
      ao acertar noutro (riso, 80%) e sozinhos de 12 em 12-20 s. Pausa entre falas 0,8 s (era 2,5 s).
- [x] **Zip com todos os sons organizados** (nomes claros, variantes separadas por personagem e LEIA-ME de onde/quem usa cada um): entregue no chat.
- [x] **Raridades dos karts**: proposta dada no chat (3 Comum / 3 Raro / 2 Épico / 2 Lendário / 2 Celestial). Não aplicada — à espera do Augusto.
- [ ] **Raridades das personagens** (bloco 1): ainda à espera da decisão.
