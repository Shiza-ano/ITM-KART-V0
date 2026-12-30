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

## Bloco 3 (v0.9x) — 23/11/2026

- [x] **Raridades das personagens** (escolha do Augusto) em `ITMClasses.raridade` e nas cartas (`cartas_3d.py` → `RAR`):
      Comum Paulo, Mourão, Jhonny B, Santos, Vicente · Raro MJC, Hélder, Paula, .PNG GUY · Super Raro Team Dino Guy,
      Francesinha, Coxinha, Cria do Rio · Épico Mecha Paulo, Rui Turbo, Paulo Animatronic · Mítico Mei Vox, Mentelisa, Magma ·
      Lendário Gavião, Dino, João o Sujo · Celestial Espectro, Dragão Azul. As skins herdam a raridade da base. Cartas e retratos refeitos.
- [x] **Kart dourado só no LENDA (nível 5)**: na garagem dá aviso "O DOURADO SÓ EXISTE NO NÍVEL LENDA"; na corrida só fica dourado
      com nível 5. Os comandos ADM do dourado continuam a funcionar.
- [x] **TESTE: +15 km/h em todos os karts** (`ITMGaragemTeste.TesteKmhExtra = 15f`; pôr a 0 para tirar).
- [x] **Óculos da skin Equipa Dino (Cria do Rio)**: hastes e dobradiças até aos lados da cabeça (`ITMVersoes.Oculos`).
- [x] **Coroa LENDA**: as placas das pontas das asas (frente e trás) agora são iguais dos dois lados (antes uma apontava para cima e a outra para baixo).
- [x] **Ninja LENDA novo** (o antigo com textura IA só foi desativado — está comentado no `ITMGaragemTeste`).
- [x] **Tanque LENDA e Chuveiro LENDA** refeitos de raiz (`Ferramentas/estilo_novo/lendas_v09v.py`).
- [x] **Emotes gerais**: saíram Palmas, Pulinhos no ar, Guitarra e Dança do kart (pareciam os exclusivos do Jhonny B e do Vicente);
      entraram MOONWALK, RUNNING MAN, FLOSS e BATERIA NO AR.
- [x] **10 emotes exclusivos refeitos**: Paulo (Baiano de gema), Paulo Judo (Ippon), Paulo Golden (Springlock), Dino (Rugido),
      Mecha Dino (canhões + laser), Santos (Fit check), .PNG GUY (Ctrl+Z), Santos Gym (treino com halteres), Paula (caracóis ao vento
      e beijinho), Dragão Azul (sopro de fogo azul). Efeitos novos em `ITMEmoteFX`.
- [x] **Perguntas sobre o kart dourado e os stats**: respondidas no chat (proposta das gemas à espera do OK).
- [x] **Vídeo do YouTube (técnica URP)**: resumo em `V2/notas/video_urp.md` (no ramo `v2-unity6`).
- [~] **V2 em Unity 6.3 (6000.3.29f1)**: tag `v1-final` + ramo `v2-unity6` + pasta `V2/`. Ver `V2/LEIA-ME.md` no ramo.
- [ ] **Vídeos de gameplay** (pistas que parecem travar o piloto): à espera dos vídeos → guardar em `V2/videos/`.

## Bloco 4 (V2, Unity 6.3) — 23/11/2026 · a partir daqui trabalha-se no ramo `v2-unity6`
- [x] V2 abriu e correu no Unity 6000.3.29f1 (falta importar os TMP Essential Resources se os textos aparecerem em blocos).
- [x] **Gemas** (`ITMGemas.cs`): só compram o DOURADO de um kart LENDA, que dá +4 km/h. Ganham-se: 1 por evento novo de taça
      (20), 3 por boss (15), 2 por semana de equipas. Preço: Comum 4 · Raro 5 · Épico 6 · Lendário 8 · Celestial 10 (12 karts = 75).
- [x] **Possuídos**: vencer a Taça do Espectro abre TODOS (o Espectro já se juntava como piloto).
- [x] **Segredo dos Imponentes**: depois disso, repetir os 5 eventos da Taça do Espectro com o Espectro (ou o Magma) dá a versão
      IMPONENTE e o título roxo **ARAUTO DO FIM** (`ITMEquipas.EventoCom`). Na carta aparece "??? — SEGREDO".
- [x] **"Bater em nada" nas curvas angulares**: as bordas da pista (muro, lancil, berma, estrada) dobravam-se por cima da estrada
      nas curvas mais apertadas que a largura → colisor invisível. Corrigido no construtor (`Borda`) e nos muros só dos bots
      (`ITMBermaBots`). `VersaoConstrutor` = 8: o **2b refaz todos os mapas**.
- [x] Sons: Onda, Trovoada, Fumo, Laser, Lava e Muro novos; voz nova da Mei; Paula sem "Escolher 1"; Mecha Paulo +8,5 dB.
- [x] Música a 100 % sem baixar, fade entre músicas, fanfarra a 45 %, drift 85 % mais baixo, `podio.mp3` e `mapa_<nome>.mp3`
      (ver `Ferramentas/sons/LEIA-ME.md`). Faltam os ficheiros das músicas sugeridas pelo tester (o Augusto/tester arranja).
- [x] PNG para o menu: Santos+Coroa, Dino+Dragão, Paulo+JDM 09, Mei Vox+Pesadelo, 5 ângulos (`Ferramentas/prev_combo/`).
- [x] Contas da economia: dadas no chat (resumo: ~294 000 moedas para ter tudo; 74 % são gomos dos karts).
- [ ] **Ninja LENDA "ultra"** (referência de carro real + katanas) — próximo bloco.
- [ ] **Garagem**: fundo com mais vida — próximo bloco.
- [ ] **Possuídos melhorados** (menos os Imponentes) — próximo bloco.
- [ ] **Apanha-fruta** melhorado — próximo bloco.
- [ ] **Rio A-B**: parte da vegetação (parece Açores) → Rio a sério (Mata Atlântica, Corcovado, Pão de Açúcar, calçadão…) + nova foto.
- [ ] **Obstáculos antigos** dos mapas de 3 voltas: refazer, únicos por mapa.
- [ ] Mais SFX (bater, clicar, apanhar caixa) — o tester vai estudar.

## Bloco 5 (V2) — 23/11/2026
- [x] **Preços justos dos gomos**: LENDA de um Comum 10 600 → 7 860 moedas; Celestial 27 550 → 15 720; os 12 karts 216 250 → 135 580.
- [x] **Bots por dificuldade** (`KartAgent.Habilidade`: Fácil 0,35 · Normal 0,6 · Difícil 0,82 · Insano/boss 1): travam mais
      cedo/tarde, linha mais ou menos limpa, reflexos e erros de vez em quando (só nos fáceis).
- [x] **Reflexos reais nos karts** (`ITMReflexo` + `ITM_Toon` com `GlossyEnvironmentReflection`).
- [x] **Menus novos**: ITM > V2 > 2 (SSAO + Forward+ + GPU Resident Drawer), 3 (PC fraco: 77 % + STP), 4 (build de PC).
- [x] **2 comandos para 2 jogadores** (Input Manager com eixos "J1/J2 Horizontal"; A acelera, X trava, B item, Y salto, RB/LB drift).
      Não instalei o pacote Input System novo: a versão errada no manifest pode impedir o projeto de abrir.
- [x] **Apanha-fruta**: combo, fruta dourada (vale 3), fila perfeita (+3), cada fruta dá um empurrão de velocidade.
- [x] **Ninja LENDA "Shinobi GT"** (`k_ninja_lenda2`): hipercarro largo com cavas, katanas nas soleiras e atrás. [~] pode precisar de mais uma volta.
- [ ] Luz cozinhada (APV): precisa de "bake" no Editor por mapa — fazer num bloco com o Augusto no Unity.
- [ ] Garagem com mais vida · possuídos melhorados · vegetação do Rio A-B + foto · obstáculos antigos únicos por mapa.

## Bloco 6 (V2) — 23/11/2026 (bloco grande para os testers)
- [x] **Ninja LENDA "Shinobi SS"** = Chevrolet Camaro SS roxo descapotável (`k_ninja_lenda3`): riscas pretas no capô e na mala,
      power dome, grelha estreita, faróis com halo, guelras, ancas, para-brisas, ducktail, 4 farolins, escapes duplos e as
      katanas cruzadas atrás do banco. Pintura do Ninja: roxo vivo 8a3cff, jantes pretas (todos os níveis).
- [x] **Garagem com vida** (`ITMGaragemVida`): ecrã com as fotos dos mapas, posters, taças, faíscas de soldadura, pneu a rodar,
      pirilampo, néon "OPEN 24H" a piscar, poeira no foco, candeeiro a tremeluzir, cones, macaco, mangueira.
- [x] **Possuídos melhorados** (`ITMPossuidoFX` + chifres curvos): fumo e brasas, auréola partida a rodar, cristais em órbita.
- [x] **Rio A-B** (`Ferramentas/rio_mata.py`, amostras 780-1420): mata atlântica (ipês amarelos/roxos, bananeiras, figueiras,
      embaúbas, palmeiras-imperiais, bromélias), favelas nas encostas, Pão de Açúcar + Urca com bondinho, Dois Irmãos,
      Arcos da Lapa e 2 mirantes. Guarda o que tirou em `mt_tirados` (pode correr-se outra vez). Foto nova (câmara manual).
- [x] **Obstáculos únicos por mapa** (17 estilos novos em `ITMObstaculo`, tabela `EstilosAB`).

## Bloco 7 (V2) — 23/11/2026
- [x] **Luz cozinhada (APV)**: menus ITM > V2 > 5a (só o mapa aberto) e 5b (todos os mapas). Liga o APV no pipeline, põe um
      Probe Volume global, marca o cenário fixo como Contribute GI a receber pelas sondas (sem lightmaps), sol em Mixed e cozinha.
      Os materiais Lit dos mapas usam a luz cozinhada; o ITM_Toon (karts e pilotos) continua com a luz ambiente.
- [x] **Menu principal com o layout novo** (referência ITM_KART_14): logo grande em cima à esquerda; JOGAR verde em destaque e
      2 JOGADORES / DESAFIOS / PERFIL amarelos por baixo (botões "3D" com lábio, contorno, brilho e linha de luz); JOGAR JÁ
      azul-ciano por baixo do PERFIL; lado direito: mapa da semana, DESAFIOS DE HOJE e o evento DINO vs MAGMA; passe em
      baixo a toda a largura; ícones e moedas em cima à direita. Lado direito preso à direita e o passe preso ao fundo
      (outras proporções de ecrã). Gradiente da esquerda mais leve. O fundo NÃO foi mudado.

## Bloco 8 (V2) — 24/11/2026 (bugs do teste)
- [x] Modo Pesadelo: o cartão NUNCA aparece no menu; CTRL+SHIFT+ALT+P (ADM) abre logo o painel no menu principal.
- [x] Passe: "PASSE DE ...", "NÍVEL" e "ver tudo" passaram para dentro da caixa (x -790 → -735).
- [x] Skins possuídas: tirado o `ITMPossuidoFX` (partículas/cristais rebentavam a garagem e a escolha de personagens).
- [x] Garagem: saiu o ecrã com nomes dos mapas e o texto "OPEN 24H" (TextMesh via-se por cima de tudo); entrou bandeira
      axadrezada, elevador com carro tapado, carrinho de ferramentas, motor no suporte, compressor, bidões, estante de pneus,
      extintor, relógio, quadro elétrico, banco, deitador, escapes e para-choques encostados, ralo.
- [x] ITM_Toon: de ~1700 para 72 variantes por passe (o "Compiling shader" demorava minutos).
- [x] Vídeo Rio A-B: HUD do Karting ("Current", "Laps 0/1") escondido; câmara salta para trás do kart depois do FORA DA
      PISTA (antes via-se o kart gigante); prancha de surf nova (areia, riscas, néon); ipês/embaúbas sem a "coluna" (cilh→cil).
- [x] `.gitignore` com os dados do APV (*.CellData.bytes etc., >100 MB).
- [x] Ninja LENDA 4 (`k_ninja_lenda4`): mais alto/largo, guarda-lamas alargados, splitter e canards, saias e difusor de
      carbono, asa GT, sobrancelhas LED roxas, barra de farolins; riscas pretas mantidas.
- [x] (24/11, 2.ª parte) Muros invisíveis dos bots (`ITMBermaBots`) DESLIGADOS (`Ligado=false`): eram a causa do "bater no
      nada" nas curvas com subida (kart desfez-se a 129 km/h aos 62 s do vídeo). Bots: ignoram os outros karts nos 1.ºs 3 s
      e depois só se desviam de quem estão a apanhar (>4 m/s) — acabou o "às voltas" na partida.
- [x] Possuídos: auréola partida a rodar + 2 cristais a flutuar (`ITMVersoes.Possesso` + `ITMPossuidoMexe`), sem partículas.
- [x] Ninja LENDA 5 (`k_ninja_lenda5`): alto e quadrado, cara de ninja (máscara preta + olhos néon), ram-air, fitas do hachimaki.
- [x] (24/11 tarde) Bots presos na partida: o índice inicial do `KartAgent` escolhia o ponto mais perto em 3D — nos ganchos
      do Rio A-B era o troço de baixo. Agora pesa a altura 4x, exige o sentido do kart e na partida A-B só procura nos
      primeiros 150 pontos. `ITMPista.Resgatar` num A-B já não manda o kart do início para o FIM (idx-2 dava a volta).
- [x] Curvas inclinadas: cápsula do kart sobe e encolhe (`ITMConducao.AjustarCasco`): folga ao chão ~40 cm (era ~13).
- [x] Menu: JOGAR (345,432; 545x140) mais sozinho, amarelos em 600/697/794 (420x76), logo mais acima; bandeira axadrezada
      a ondular à esquerda (`ITMBandeiraUI`, malha com onda e sombreado). Corrigido o gradiente (linha comentada sem querer).
- [x] Foto do Rio A-B: sem câmara manual (dava chão rosa), agora na mata a 30% do traçado ("v2b").
- [x] Ninja LENDA: flancos com faixa preta com corte de katana, linha néon, shuriken dourado na porta, frisos, escape lateral.
- [x] (24/11 16h) PAREDES INVISÍVEIS em todos os mapas e para todos (`ITMBermaBots` refeito): polilinha da borda a W+1,0 m
      (fim do lancil; o muro de tijolo está a 1,15), inclina com a estrada, 3,5 m de altura, camada Ignore Raycast, sem atrito;
      nas curvas apertadas o pedaço de dentro que dobra para trás não se põe. Cápsula do kart: folga ~30 cm (com 40 passava
      por cima do muro baixo, aos 46 s do vídeo).
- [x] Fim da corrida: MENU → CONCLUIR (vai para a garagem e o kart sobe do chão: `ITMGaragemTeste.EntrarComElevador`).
- [x] Menu: palco a ocupar o ecrã todo (moedas/ícones encostados à direita, passe esticado com 30 px de margem, centrado);
      saiu o cartão DESAFIOS DE HOJE; bandeira refeita com tiras RawImage (a malha própria não aparecia).
- [x] (24/11 19h) Bots presos "no nada": nos A-B os pontos depois da meta são o REGRESSO à partida (acaba por trás da
      grelha, z -100 → -2 no Rio A-B); as paredes desse troço cortavam a estrada e a grelha. Agora só até fimIdx+30.
      HUD "Current:" do Karting escondido a corrida toda.
- [x] Testers: caixa já não dá turbo a quem tem item; música do menu volta a tocar na garagem/mapas depois de uma corrida
      (OUTRO MAPA / CONCLUIR); karts dos outros a mais de 25 m sem sombra (FPS com gente à frente).
- [x] Menu dentro da margem (maquete ITM_KART_16): coluna esquerda +28 px, passe a 64 px das bordas, evento -46 px;
      bandeira 1060x1560 a -14° (borda ~880 px em cima, ~650 px em baixo).
- [ ] CONVERSA (não mexer ainda): remodelação por BIOMAS (estilo ABGO), modo história com taças, personagens ganhos e não
      comprados, karts por bioma (5+), free play; testers contra o passe e os ícones novos.

## Bloco 9 (V2.1f) — 24/11/2026 · MODO HISTÓRIA POR BIOMAS (feito de uma vez, para testar tudo)
- [x] `ITMHistoria.cs` (dados e regras: 6 biomas × 4 pistas × 5 eventos, rondas, estrelas, prémios), `ITMHistoriaUI.cs`
      (ecrã do mundo + ecrã da pista estilo ABGO: retrato grande ao centro, 4 modos à volta, GO!, GARAGEM do bioma) e
      `ITMHistoriaCorrida.cs` (meta do troço, caixas na Caçada, contagem do Cronómetro, tempestade no boss).
- [x] Desbloqueio: 3 estrelas no tutorial, 6 nas pistas, 8 no boss; rondas com habilidade 0,62 / 0,82 / 1,0 e o rival a
      97 / 100 / 103,5 % da velocidade do jogador (+2 % no boss); escolta de bots na 2.ª/3.ª ronda do boss.
- [x] Raridades novas (Mítico abaixo de Lendário; Espectro Celestial, Dino Lendário, Magma Mítico). Personagens ganham-se na
      história; skins compram-se com JOIAS. Free play: modo TAÇAS tirado, mapas abrem pela história.
- [x] Joias (`ITMGemas.cs`): 1 por cada 3 ★ novas, 3 por personagem, 10 por boss, 15 por bioma perfeito, 1 por dia nos
      desafios; gastam-se em karts (12/18/26/40), dourados (4–10), skins (6 + 2×raridade) e troca 5 joias = 1000 moedas.
- [x] 24 karts por bioma; 12 NOVOS feitos em Blender (`Ferramentas/estilo_novo/karts_v21.py`, `karts_garagem.py v21`), cada
      nível com peças próprias (L1 sucata com objetos improvisados, L2 remendos, L3 pintado, L4 extra turbo, L5 LENDA).
- [x] Ícones dos power-ups redesenhados em cartoon plano (`Ferramentas/icones_cartoon.py`, SVG → PNG 256).
- [ ] Por fazer/a ver no teste: missões por personagem; a aura do boss na ronda com escolta pode ir para o bot errado;
      confirmar personagens com o grupo; nomes dos troços são provisórios.

## Bloco 10 (V2.1g) — 24/11/2026 · correções do 1.º teste do modo história
- [x] Cartões dos biomas não davam clique (a máscara da imagem apanhava o rato); textos escuros dos botões sem contorno
      (MENU / troca de joias / GARAGEM estavam borrados); nome do kart na garagem cabe na aba (nomes compridos).
- [x] Arte desenhada de cada bioma + símbolo (`Ferramentas/biomas_arte.py` → `ITM_UI/Biomas/`), também no menu.
- [x] Elétrico 28 → ELÉTRICO 67. Carro Fúnebre → ABÓBORA ASSOMBRADA (`abobora`). ITM escrito no Kart do Colégio.
- [x] LENDAS refeitos: Trenó (sem rodas, 4 esquis), Vulcão, Fusca (portas em asa de gaivota), crânio do T-Rex (todos os
      níveis), Fórmula (sem peças a voar). Coluna do volante desce até ao chão em todos os karts (reexportados os 24).

## Bloco 11 (V2.1h) — 24/11/2026
- [x] Cartões dos biomas e modos à volta do personagem não davam clique: `ITMUI.Img` cria imagens com raycastTarget=false;
      as imagens com Button têm de o ligar (`mold`/`anel.raycastTarget = true`).
- [x] Luz cozida partilhada por ZIP (não vai para o git): ITM > V2 > **5c** exporta para o Ambiente de Trabalho
      (`ITM_Luz_<data>/ITM_Luz_1deN.zip`, ≤1,8 GB cada, para Releases do GitHub) e **5d** importa (escolher a pasta dos ZIPs).
- [x] LENDAS novos: Diligência "Xerife de Ouro" (compressor hot-rod, baú do tesouro, cavalo dourado) e Abóbora "Rei Abóbora"
      (arabescos de ouro, coroa, patas de aranha, asas de folha, fantasmas, candelabro).

## Bloco 12 (V2.1j) — 26/11/2026
- [x] Admin: CTRL+SHIFT+ALT+H (biomas, pistas e mapas) agora em QUALQUER ecrã (no menu disparava 2× e anulava-se);
      U (libera tudo) também abre a história/mapas; Z = ZERAR o jogo (história, joias, desbloqueios; moedas ficam).
- [x] Free play: 3 mapas abertos desde o início (Colgaia, Favela, Canyon A-B); o resto abre na história.
- [x] Fim de corrida da história: MODOS (volta aos modos da pista) e CONCLUIR (garagem DO BIOMA); sem botão pré-escolhido
      (o espaço repetia a corrida). JOGAR abre sempre o mundo (antes abria a última pista).
- [x] Garagens dos biomas com interior próprio (`ITMGaragemBiomas.cs`, partial do ITMGaragemTeste): Porto (azulejos,
      pipas, janela da ponte), Atlântico (cabana, aurora, lareira), Brasil (barracão de praia), Faroeste (saloon),
      Riviera (showroom néon), Espectro (cripta com abóboras).
- [x] Apanha-fruta à AB Go: trilhos contínuos de fruta grande, rebentamento de sumo, pontos com multiplicador (x2..x5),
      barra de progresso no topo com as 3 estrelas, só desenha a fruta a <160 m.
- [x] Hipnose: -35 % de velocidade e ziguezague forte (antes quase nada); apanha os de trás se fores em 1.º.
      Pastel de nata: 25 m/s mais rápido do que o alvo (mín. 55 m/s; antes 32 m/s e nunca apanhava).
- [x] 2 jogadores: só free play (limpa estado da história ao entrar).

## Bloco 13 (V2.1l) — 26/11/2026 · atualizações A + B (entrega a 7/12)
- [x] Economia: dicas únicas (1.ª garagem: moedas = melhorias, joias = karts/dourados/skins; 1.ª joia); "gomos" passam a
      chamar-se MELHORIAS nos textos; melhorias 40 % mais baratas; +15 km/h de teste tirado (TesteKmhExtra = 0).
- [x] JOGAR → ecrã "COMO QUERES JOGAR?" com 2 cartões (MODO HISTÓRIA / FREE PLAY) + MISSÕES e EVENTO DA SEMANA;
      a faixa VOLTA AO MUNDO do menu vai direto aos biomas.
- [x] Teclas na hora certa (10 primeiras corridas): "CARREGA E PARA USAR O ITEM" com item na mão; "MANTÉM SHIFT
      PARA FAZER DRIFT" ao virar a fundo sem derrapar (máx. 4 por corrida).
- [x] Free play: 6 mapas abertos de início (1 por bioma); karts do free play do mais fraco ao melhor (VL no LENDA).
- [x] `ITMMissoes.cs`: 3 missões por personagem (3 corridas · 3 pódios · 1 de estilo), 2+3+5 joias.
- [x] `ITMEventoSemana.cs`: evento semanal (8 rodam: natas, turbos, bombas, insano, ataques, fruta), 3 joias + 1000 moedas.
- [x] Ranking do contra-relógio com top 10 por mapa (carregar no mapa).
- [x] Garagens dos biomas: faixa do nome por baixo do escudo (tapava as setas e o VL).

## (histórico) IDEIA EM ESTUDO (24/11): MODO HISTÓRIA POR BIOMAS (estilo ABGO)
- 6 biomas, cada um = 1 A-B + 2 circuitos (usa os 6 A-B e os 12 circuitos). "Volta ao Mundo ITM":
  Porto (Porto A-B, Porto, Colégio) · Atlântico Norte (Açores, Base Mecha, Lapónia) · Brasil (Rio A-B, Favela, Arena) ·
  Faroeste (Canyon A-B, Canyon, Dino vs Magma) · Riviera do Futuro (Mónaco A-B, Mónaco, Galactic) · Reino do Espectro
  (Espectro A-B, Espectro, Pizzaria).
- 4 pistas por bioma = 4 personagens: P1 troço de cima do A-B (~1,5 km), P2 circuito A, P3 circuito B, P4 boss no A-B completo.
  Porto dá 3 (P1 é tutorial com o Paulo); os outros 4 cada → 23 + Paulo = 24.
- 5 eventos por pista: Corrida, Apanha-fruta, Cronómetro, Caçada (★ por cada 1/3/5 acertos com itens) + Desbloqueio
  (abre com 7 das 12 ★; 1 contra 1 com o personagem, 3 rondas: habilidade 0,6 / 0,8 / 1,0).
- Raridade = posição na história (Porto comum ... Espectro celestial; o boss de cada bioma um nível acima).
- Boss: ambiente diferente no mapa (céu/luz/nevoeiro), música boss, cartão, bots protegem-no na 3.ª ronda.
- 4 karts por bioma (12 atuais + 12 novos); o Kart ITM Coroa continua o melhor e é o prémio final (vencer o Espectro). Plano completo no doc "ITM Kart V2 — Plano do Modo História por Biomas". Free play = layout atual, mapas abrem pelas taças, pilotos ganham-se (skins à venda).
- Personagens por pista (provisório): Porto: tutorial/Mourão/MJC/Francesinha · Atlântico: Santos/Mecha Paulo/Vicente/Hélder ·
  Brasil: Coxinha/Paula/Gavião/Cria do Rio · Faroeste: Team Dino Guy/.PNG Guy/Dino/Magma · Riviera: Rui Turbo/Jhonny B./Mei Vox/
  Mentelisa · Espectro: João o Sujo/Dragão Azul/Paulo Animatronic/Espectro.

## Bloco 13 (V2.1j) — 26/11/2026
- [x] **4.ª simulação com 100 jogadores** (doc "ITM Kart V2.1j — Simulação com 100 jogadores"): média 7,5 → 7,8; 93 de 100
      dão 7 ou mais (eram 84); 1 h por dia 86 (eram 83). Subiu mais: som e música (6,5 → 8,2), fãs de AB Go (7,7 → 8,4).
      Desceu: progressão e economia (7,6 → 7,4: moedas, joias e gomos confundem; LENDA caros). Pedidos: online 16,
      economia 20 (11 + 9), ranking do contra-relógio 10, mais personagens 10, missões por personagem 9.

## Bloco 14 (V2.1m) — 26/11/2026: escolha nova, Indian Pride fora, perfil revisto
- [x] Ecrã "COMO QUERES JOGAR?" refeito: 2 cartões 760×720 com faixa do nome, imagem grande (biomas em leque / foto do
      último mapa), frase, pílula de progresso e botão JOGAR dentro do cartão; sem pulsar.
- [x] Cliques: o plano B (zonas) já não dispara através das janelas (EVENTO/MISSÕES) nem por cima de botões.
      VOLTAR da garagem do free play → escolha (antes ia ao menu).
- [x] Indian Pride (id 7) fora de missões (99, eram 102), contagens (33), títulos, maestria e fita dos créditos.
- [x] Personagens só pela história: o boss das taças já não dá o piloto; o passe nível 15 dá 15 joias; o João o Limpo
      (skin) compra-se com joias (o segredo do chuveiro desligado).
- [x] Perfil: separador TAÇAS → HISTÓRIA (6 biomas, ★, pistas, boss, caras); resumo com ★/288, bosses x/6, personagens x/33.
- [x] Títulos: só o nível de FAMA mais alto de cada personagem na lista; 4 títulos de maestria em falta (Mei Vox, Rui
      Turbo, Mei Sakura, Rui Retro). Conquistas: "TAÇA NA ESTANTE" → "DONO DO BIOMA"; "VOLTA AO MUNDO" → "PASSAPORTE
      CARIMBADO" (e só conta mapas que existem).
- [x] Verificação: agora com o Roslyn (dotnet-sdk-8.0 instalado na sessão); stubs: RectTransformUtility, RaycastAll, ZipArchive.
- [ ] Por decidir: desafio semanal "eventos das taças" (taças são só free play); folha de testes para 5–10 testers.

## Bloco 15 (V2.1n) — 28/11/2026: Kuma substitui o Paulo Judo, nova ordem da história
- [x] **Kuma** (id 1, era o Paulo Judo): o peluche real do Paulo (cabeça grande castanho-clara, manchas castanhas nos
      olhos, focinho creme, quimono branco) + FAIXA PRETA. Modelo em `personagens_base/ITMElenco.cs` (C1_Kuma) →
      `personagens_hd.py`; materiais `kuma_*` em ITMMateriaisExtra. MÍTICO, LEVE, poder IPPON (projeta o kart da frente),
      voz = Paulo mais aguda (`ITM_Vozes/kuma`), emote IPPON e título FAIXA PRETA mantêm-se. Ficheiros `01_Kuma.png`.
- [x] Skins: Mecha Paulo passa a skin do Paulo (como Mecha Dino/Dino; usa o poder do Paulo). Continua a ganhar-se na história.
- [x] Ordem nova (provisória, o Augusto vai ver se faz sentido): Porto Jhonny B · Mourão · MJC · Francesinha |
      Atlântico Paula · Mecha Paulo · Vicente · Hélder | Brasil Coxinha · Santos · Gavião · Cria | Faroeste igual |
      Riviera Rui Turbo · Kuma · Mei Vox · Mentelisa | Espectro igual. Raridades: Jhonny Comum, Paula Rara, Santos S. Raro.
      Quem já tinha a pista feita recebe o personagem novo dela (ITMDesbloqueios.Verificar).
- [x] Cartas, retratos e ícones de poder refeitos para TODOS com as raridades certas da V2.1 (estavam com as antigas).

## Bloco 16 (V2.1o) — 28/11/2026: pente fino (bots, dano, lixo) e preparação da entrega (7/12)
- [x] Bots: nunca acima de +2 % do kart do jogador nem do Coroa LENDA (141 A-B / 121 circuitos); fator INSANO 1,01→1,00,
      ritmo +3 % no máx. (era +8 %), aceleração INSANO 1,25→1,12, viragem 4,9→4,6. Intro sem o "150 km/h".
- [x] Dano: estilhaços sem física (os karts batiam neles = "bater em nada"); jogador aguenta 7 pancadas (eram 5; bots 8);
      muro só parte acima de ~61 km/h de frente (era 47). Bola gigante guarda metade da velocidade.
- [x] Lixo: 4 cenas do Karting fora da build (MainScene, Win, Lose, IntroMenu), lista "prefabs" do ITMPilotos (30 prefabs
      antigos na build), Baking Sets/LightingData/ReflectionProbes órfãos (~11 MB), ITMArrastar, ITMTeclas, ITMLuzZip,
      menus 5a/5b/5e (APV).
- [x] Entrega: ITM > V2 > 4 faz a build com nome "ITM Kart" + ícone da coroa e cria Builds/ITMKart.zip.
- [ ] GDD_ITMKart.pdf · decidir raridades/poderes · tirar os poderes únicos das caixas?

## Bloco 17 (V2.1p) — FEITO a 28/11
- [x] Ícone do .exe = a COROA (3.ª imagem) — já é o `Icone/icone_exe.png` usado no ITM > V2 > 4.
- [x] Tirar das caixas os 8 poderes que são de personagens (Onda, Bolha íman, Bomba, Tornado, Órbita, Voo, Mergulho,
      Hipnose) → ficam 11 itens: Óleo, Bola, Muro, Escudo, Fumo, Turbo, Nata, Triplo turbo, Bola de picos, Modo lenda, Trovoada.
- [x] Kuma com IPPON PRÓPRIO (diferente do Mergulho do Gavião): agarra o kart da frente e atira-o para trás, sem voar.
- [x] A SEGUIR: ajuste de força dos poderes pela raridade (Francesinha só o 1.º, Cria 3 chinelos, Hélder 3 turbos + escudo,
      Team Dino 2 picos teleguiados, MJC bomba mais pequena, Animatronic onda maior que a da Mei Vox).
- [x] Raridades vs visual: ver a análise (bosses "normais" a mais: Hélder, Cria, Mentelisa; Santos e Hélder parecem Comuns).
- [x] ADMIN: APAGAR os atalhos M, K, N, F, U, B, H. Ficam J, T, L, P, Z, C. O J passa a ser um painel de admin 100 %
      completo e atualizado: personagens, skins, versões, karts (e níveis/dourado), pinturas, emotes, exclusivos, mapas do
      free play, biomas/pistas/estrelas da história, moedas e joias (substitui o M), XP/fama, taças, extras, títulos.
- [ ] GDD_ITMKart.pdf (depois). Entrega: 7/12 até às 11:30 (Teams aceita várias submissões).
- [x] V2.1p extra: Santos (fio de prata, brinco, t-shirt branca), Santos Gym (fita, luvas, placa), Hélder (fato de ski
      vermelho, luvas, óculos de ski na testa), João o Sujo (coroa de lata com caricas, capa de saco do lixo, tampa-escudo),
      João o Limpo (ceptro de sabonete, bolhas, patinho). Gavião ↔ Cria do Rio: Gavião Épico, Cria S. Raro.
- [x] Óculos da EQUIPA DINO: hastes curtas que entram na cabeça (eram barras compridas a flutuar) e aro no máx. 70 % da cabeça.
- [x] Spritesheets (personagens + skins, karts LENDA na ordem do free play) enviadas ao Augusto (não estão no repo).

## Bloco 18 (V2.1q) — 28/11/2026
- [x] Passe do Mês apagado (código, ecrã, sprites passe_*); taças antigas do free play apagadas (ITMJanelaTaca, botões,
      separador do admin, desafio semanal). O ITMTacasAB fica só como motor do BOSS da história. Possuídos e o segredo
      do Imponente passaram para a história (vencer o Espectro; 4 eventos da Queda do Espectro com 3 ★ com Espectro/Magma).
- [x] Lixo: ITMKenney + 16 malhas kn_*, fundo de teste do menu (atalho F).
- [x] Progressão: desbloqueio 5/6/7/8 ★ (Porto P1 3 ★) e o BOSS pede também 16–26 ★ no bioma; rivais mais fortes por bioma.
- [x] Ecrã da VITÓRIA FINAL (ITMVitoriaFinal.cs) ao vencer o Espectro (1 vez); admin CTRL+SHIFT+ALT+V para ver.
- [x] COMO JOGAR (3 cartões) na 1.ª vez e na PAUSA; tutorial completo atualizado (sem taças/passe, 7 pancadas).
- [x] Áudio (testers): volumes MÚSICA/EFEITOS/VOZES nas opções (passos de 5 %), música 75 % (menu × 0,8), itens −30 %,
      drift 2× mais alto, clique baixinho de volta, sons de toque/impacto/turbo, bola = pontapé (sem o som de canhão).
- [x] Desempenho: pilotos dos bots sem sombras, luzes pequenas sem sombras, metade do rasto do kart.
- [ ] Testers ainda pedem: som de drift com início, música própria de cada mapa (mp3 em Resources/ITM_Musica/mapa_<nome>.mp3),
      música do pódio (podio.mp3). Multijogador LAN: fica para depois da entrega.

## Bloco 19 (V2.1r) — 28/11/2026
- [x] Música: Arena = mistura das faixas do Arena.zip (a "arena (2)" vinha em silêncio, -91 dB); voltas_2 apagada;
      ab_2 só no Canyon; novas: Rio 2, Pizzaria (dos 40 s), Mecha 1 e 2, Mecha·Espectro·Dino, 3 Voltas II, Boss Final.
      Tudo em Ogg sem silêncio nas pontas (loop sem buraco). Listas por mapa no `ITMMusica.Listas` (≥3 por mapa, Arena 1).
      Jingle do fim com fade (1,2 s a sair / 1 s a entrar) e sem o som de vitória do GameFlowManager do Karting.
- [x] Fala ao trocar de SKIN; porta única no `ITMHistoria.Comecar` (boss/rival fechado nunca arranca).
- [x] Opções: GRÁFICOS com 4 níveis (BAIXO/MÉDIO/ALTO/ULTRA: escala 70/85/100/100 %, sombras 25/50/90/150 m, MSAA);
      ECRÃ INTEIRO a sério (só no jogo exportado). Legenda dos ícones numa pílula por baixo; DESAFIOS sem botões tapados.
- [x] Modelos: Sujo (coroa oca por cima do cabelo, capa com forro roxo/arminho/bainha), Hélder (fato branco acolchoado,
      detalhes pretos, esquis às costas), Cria (corrente nova no peito), óculos Dino do Limpo (ignoram o patinho).
- [x] Admin: saíram as 2 "FUGA" do Pesadelo (Animatronic e Golden compram-se; Pesadelo fica só para dev).
- [ ] Faltam exclusivas: Rio (2/3), Pizzaria (1), Dino vs Magma e Espectro (1 partilhada), Canyon (1).

## Bloco 20 (V2.1r, 2.ª parte) — 28/11/2026
- [x] Músicas com GUID novos (o Unity não as carregava; se continuar mudo: botão direito em ITM_Musica > Reimport) e
      plano B (se a escolhida não carregar, toca outra da lista; aviso na consola).
- [x] Boss/rival com cadeado: o botão GO! nem aparece. Pausa: COMO JOGAR trocou com VOLTAR AO MENU.
- [x] Hélder: esquis azuis e mais baixos. Sujo: sem coroa; efeitos reduzidos (3 moscas em vez de 7, fumo 3x menos, 1 onda).
- [x] Conta local (GUARDAR/CARREGAR CÓPIA nas Opções) e MODO APRESENTAÇÃO (CTRL+SHIFT+ALT+A liga/desliga). Ver V2/LEIA-ME.md.

## Bloco 21 (V2.1r, 3.ª parte) — 28/11/2026 (testes do .exe)
- [x] Conta NOVA: o ITMKartsNaCorrida saía logo sem kart guardado (kart do Karting e 4 rivais em vez de 1). Corrigido.
- [x] Joias só para karts/dourados/skins: saiu a troca 5 joias = 1000 moedas.
- [x] CTRL+SHIFT+ALT+K = recuperar o título ADMIN SUPREMO DO ITM (TEMPORÁRIO: apagar no ITMJornada depois).
- [ ] "Sem chão" no .exe: falta saber em que mapa.

## Bloco 22 (V2.1s) — 30/11/2026 (testes do .exe + testers)
- [x] Terreno/relevo invisível no .exe: variantes "instanced" do terreno e do nevoeiro deixam de ser cortadas na build
      (GraphicsSettings: Instancing = Keep All, Fog = todos) e o jogo já não força o drawInstanced.
- [x] Som horrível ao entrar no mapa: som geral a 0 nos 1,5 s iniciais e sobe em 0,5 s. Sons do semáforo do Karting
      (StartSound01/02) silenciados. Música por defeito 40 %. Jingle do fim < 1 s.
- [x] Boss certo no Espectro (segue o piloto do boss, não o 1.º lugar). Opções na pausa; clicar fora fecha os painéis.
- [x] Economia: karts com preço pela posição no bioma (6/10/16/26 + 4/6/8/12 por bioma), só de biomas abertos;
      4.º kart de cada bioma é o mais rápido; melhorias 2x mais caras; 1 gomo grátis a cada 35 km (eram 20).
      Rival da história com velocidade FIXA do bioma (não copia o teu kart); bots mais hábeis. Pizza <-> Ninja.
- [x] Confirmação: prateado, karts, dourado, pilotos e skins (2.º clique em 5 s). Contador de joias (menu e garagem).
- [x] Sons: proximidade (itens/turbos dos bots e TNT), rajada no turbo, mini-turbo por nível, caixa, moedas, frutas,
      explosões, impactos, choque entre karts, nota alta, ippon, óleo; turbo/escudo/tornado mais baixos.
- [x] Drift contrário logo a seguir carrega; anti-capotar nas rampas; voo +35 %; fumo 1,8 s; lava 9 s; dança MACARENA.
- [x] LENDA novos (lendas_v21s.py): T-Rex "Fóssil STO" (Huracán), Nave "Hover 88" (DeLorean), Vulcão "Erupção R34".
- [ ] Multijogador (UI a inclinar, lado cinzento), chinelo/coxinha/águia com sons por projétil, nova música do Rio.

## Bloco 23 (V2.1s, 2.ª parte) — 30/11/2026
- [x] Garagem: preço "FECHADO" (o "BIOMA FECHADO" partia em 2 linhas); joias ao lado das moedas.
- [x] Raridade e velocidade pelo BIOMA em todo o lado (Porto Comum · Atlântico/Brasil Raro · Faroeste Épico ·
      Riviera/Espectro Lendário · Coroa Celestial). Biomas: Brasil banana/PIZZA/fusca/kombi · Faroeste TACO/broca/
      diligência/trex · Riviera jdm/fórmula/nave/NINJA · Espectro DRAGÃO/abóbora/pesadelo/coroa.
- [x] HUD menos poluído: etiqueta da história por baixo da caixa do item, cartão do boss mais abaixo, sem a lista de
      voltas/"melhor volta" do Karting.
- [x] Sons do tester: itemBox, click-normal1/2 (botões normais), boostNormal, miniTurbo1-3.
- [x] Fórmula Riviera com riscas verdes (L3-L5). T-Rex LENDA cor de osso com caixa torácica, cauda, garras e néon
      verde. Nave LENDA (DeLorean) sem nada por cima do piloto (portas levantadas ao lado, sem tejadilho).
- [x] (V2.1s, 3.ª parte) T-Rex LENDA de volta ao original. Karts com as 7 raridades das personagens pelo bioma
      (Porto Comum · Atlântico Raro · Brasil Super Raro · Faroeste Épico · Riviera Mítico · Espectro Lendário ·
      Coroa Celestial) e a garagem (free play e história) passa pelos karts por essa ordem.
- [x] (V2.1s, 4.ª parte) Bots já não andam em comboio: cada um tem a sua velocidade (0,95–1,05×) e aceleração
      (0,92–1,08×), diferentes em cada corrida. Build MUITO mais rápida: GPU Resident Drawer desligado e as variantes
      "Keep All" (instancing e BatchRendererGroup) voltaram ao normal (eram elas que faziam a build passar de 1 h).
- [x] (V2.1s, 5.ª parte) BOTS NOVOS (KartAgent): persona por bot (perícia/agressividade), velocidade em reta 95–100 %
      (eram 86–100 %), curvas mais rápidas para os bons, ULTRAPASSAGENS por linha alternativa (deixam de andar em
      cardume), vácuo (+3,5 %), mini-turbo à saída das curvas e ELÁSTICO (coreógrafo): atrás até +11 % de velocidade,
      muito à frente até −7 % (o rival/boss não abranda). Força pela dificuldade (Fácil 0,6 ... Insano 1,5; história 1,15).
- [x] (V2.1s, 6.ª parte) "CARREGA E PARA USAR O ITEM" por baixo das dicas; dica do carregamento sobre o modo pesadelo
      apagada; aviso da condução assistida no início da corrida + opção na pausa; turbos do jogador mais fracos
      (mini-turbo 3/5/7,5 em vez de 4/6,5/10; arranque 7; truque 5; vácuo 4,5).
- [x] (V2.1s, 7.ª parte) Bots DERRAPAM a sério (KartAgent.QuerDrift -> DriftButton: faíscas e mini-turbo verdadeiros),
      só com espaço e sem muro à frente; truques em quase todos os saltos (7/s depois de 0,22 s no ar). Dificuldade:
      habilidade 0,68..1, bots normais +0,09 de progresso, rival +0,04 (boss com o mesmo teto), elástico 1,3 na história.

## Bloco 24 (V2.1s) — 01/12/2026
- [x] **5.ª simulação com 100 jogadores** (doc "ITM Kart V2 — 5.ª simulação com 100 jogadores"): média 7,8 → 8,0;
      96 de 100 dão 7 ou mais (eram 93); 1 h por dia 94 (eram 86). Subiu mais: bots (7,5 → 8,2), bugs e desempenho
      (6,5 → 7,1), primeiro contacto (7,8 → 8,3). Desceu: itens nos circuitos (7,7 → 7,5, só 11 itens nas caixas).
      Pedidos: online 32, progressão mais difícil + LENDA/melhorias caras 24, ranking online 8, mais itens nas caixas 7.

## Bloco 25 (V2.1s) — 03/12/2026 (Trello dos testers)
- [x] Sons dos obstáculos (ficheiros do tester, `ITM_Sons/obstaculo_*.ogg`, pela distância até 40 m): bola gigante a
      rolar em cada ida, esmagadores a cair e a subir, objetos que caem do céu.
- [x] Boss nas A-B: ao chegar à meta o cartão somava a pista toda (~7 km); agora mostra "CHEGOU À META".
- [x] Fanfarra do início: a música já não fica muda nos 1,5 s do arranque (só os efeitos) e entra logo; ao saltar os
      cartões com ENTER desaparece em 0,4 s.
- [x] Ecrã CONTROLOS do menu: drift = SHIFT, salto = ESPAÇO (dizia que o drift era no ESPAÇO).
- [ ] Multijogador (UI a inclinar, lado cinzento); sons por projétil (chinelo/coxinha/nata), águia, crocância.

## Bloco 26 (V2.2, ramo `online`) — 03/12/2026: modo ONLINE "JOGAR COM AMIGOS"
- [x] Pacotes: Netcode for GameObjects 2.11.2 + Multiplayer Services 2.5.0 (Packages/manifest.json). Sem NetworkObjects nem
      prefabs de rede: só o NetworkManager criado por código e mensagens com nome ("ITMK").
- [x] Salas de 2 a 5: PELA INTERNET (código de 6 letras, Unity Relay) ou REDE LOCAL (IP do anfitrião, porta 7788, sem contas).
- [x] Sala: 5 lugares (carta, kart, PRONTO, ping, pontos), a tua escolha (piloto/versão/kart/dourado), regras do anfitrião
      (mapa, TUDO LIBERADO / O MEU JOGO, velocidade igual 132/112 km/h, itens, poderes, voltas 1-5), frases rápidas, expulsar.
- [x] Corrida: cada PC conduz o seu kart e manda o estado 20x/s; os amigos são ITMRemoto (interpolação 0,12 s). Itens e
      poderes correm em todos os PCs, quem é atingido decide no seu; choques, kart partido, nomes por cima dos karts,
      frases nas teclas 1-4, partida pelo relógio do anfitrião, grelha inversa, sem assistida/elástico/evento.
- [x] Fim: espera pelos outros (30 s depois do 1.º), RESULTADOS (tempo, melhor volta, acertos, pontos 10/8/6/4/2, destaques)
      e votação REVANCHE / VOLTAR À SALA (20 s). Missão online: 3 corridas = título PILOTO ONLINE + 1500 moedas;
      ganhar a 2+ amigos = REI DA SALA.
- [ ] Testar no Unity (2 janelas: REDE LOCAL + IP 127.0.0.1) e com PCs diferentes; ligar o projeto aos Unity Services para a internet.

## Bloco 27 (6/12/2026): site oficial novo
- `Site/` refeito para a Netlify (ramos online e v2-unity6): semáforo na abertura, pilotos com 6 versões e skins, garagem com níveis 1–5, sorteio real dos itens (pesos do ITMItens.cs), pistas filtráveis, instalação + SmartScreen + SHA-256, privacidade, créditos, 404, `_headers` (CSP), robots/sitemap. Domínio previsto `itm-kart.netlify.app`.
- O link do download (release V2.1) só funciona se o repositório ficar público.

## Bloco 28 (7/12/2026): online V2.2b depois do 1.º teste a 5
- [x] Karts online com a carenagem ITM antes do kart da garagem (ficava o kart do Karting); motor do Karting calado nos karts dos amigos.
- [x] Som online: AudioListener ficava a 0 se um frame saltasse a janela 2,5–2,6 s (ITMMusica.volPendente) + verificação aos 4 s (ITMOnlineCorrida.VerSom).
- [x] MODO ESCOLA: Relay por WebSocket (WSS) com botão no ecrã de entrada e tentativa automática quando o normal falha.
- [x] Textos sobrepostos: sala (título/subtítulo/cartas/balão), valores das regras, dica 1–4 na corrida, prémio da missão dentro dos RESULTADOS.
- [x] Cartão do início mostra a velocidade do teu kart quando VELOCIDADE IGUAL = NÃO.
- [ ] Augusto: testar em casa e na escola; build V2.2; release no GitHub; atualizar o site (FAQ do online, link, tamanho, SHA-256).

## Bloco 29 (18/12/2026): REMAKE (ramo `remake`) — mapas, condições, emotes, neve
- [x] 34 mapas: 18 remodelados com texturas Poly Haven + 16 novos (9 de 3 voltas, 7 A-B); no menu e abertos.
- [x] Condições da corrida (clima com aderência, hora, espelho) e VERSÃO NEVADA de todos os mapas (`ITMDecorNeve.cs` no 2b + `ITMNeveMapa.cs`).
- [x] Reino do Espectro em 3 fases (`ITMEspectroFases.cs`); a música repete por agora (decisão do Augusto).
- [x] Preenchimento sem zonas vazias: `Ferramentas/remake/preencher.py` (peças `rkp`; corre por cima dos JSON).
- [x] 57 emotes exclusivos novos (ids 34–90): `ITMEmotesRK.cs` + `ITMEmoteFXRK.cs`; pré-visualização em `/home/claude/prev/emotes_rk.js`.
- [x] Câmaras das fotos escolhidas mapa a mapa (`ITMFotosMapas.Sitio`); o 2b volta a tirar todas (versão "rk1").
- [x] Pilotos novos no jogo, 30 poderes únicos, itens melhorados, condução nova, interface RETA, taças novas.
- [ ] O que falta no remake: `REMAKE/LEIA-ME.md` (secção "O que falta").

## Bloco 30 (19/12/2026): REMAKE — LENDA, caderneta, cartões, teclas, repetição, fim épico, público
- Feito (ver tabela em `REMAKE/LEIA-ME.md`): karts LENDA com peças + traço; CADERNETA (carreira 18×5, 41 feitos, missões
  5 por base); títulos com raridade; cartão de batalha com foto de ação; mudar teclas; repetição; fim de corrida épico;
  público animado; 109 cores antigas da UI trocadas.
- Por decidir com o Augusto: esquema dos ecrãs antigos (menu é maquete dele), modo fotografia, hub/loja em mundo aberto,
  história/cutscenes.

## Bloco 31 (20/12/2026): feedback do teste no Unity
- 67 prints + vídeo do pódio e todos os comentários em `REMAKE/feedback_2026-12-20/LEIA-ME.md`. Só guardado: NÃO começar sem o Augusto dizer.

## Bloco 32 (21/12/2026): feedback de 20/12 trabalhado (sessão longa, o Augusto fora)
- Cores: azul principal, amarelo ITM nos botões, laranja de apoio (sai o ciano). Semáforo igual em todo o lado (0,7 s/luz).
- Corridas: pódio corrigido (figuras ficavam no ar), partículas redondas, karts LENDA sem néon/luz/rasto, céu por hora
  (`ITMCeu`, fora do espaço/Espectro/grutas), barreiras de pneus + parede invisível no início/fim das A-B, aviso de
  CONTRAMÃO novo, caras novas na barra, bots sem nome duplo, condições da seleção de mapas arrumadas, MAESTRIA nova.
- Personagens (`personagens_remake.py`): chinelos do Cria, Copa, gorro do Guna, boné do capitão, prancha, skate, Santos
  Gym sem toalha, Jhonny sem "top", Aurélio influencer, Rui Rali branco/azul, After Hours de fato, Santos sem brinco,
  Coxinha Brigadeiro, Team Espectro Guy, Paulo Nightmare, Francisco Cripto; emotes com adereços à escala. Cartas/fotos refeitas.
- Mapas (scripts por cima do JSON em `Ferramentas/remake/`): `canyon_rochas.py` (marca cr), `evereste_dia.py` (ev),
  `minhocao_predios.py` (mp), `reentrada_guerra.py` (gw), `bolsa_grafico.py` (bc), `favela_alma.py` (fa).
  Peças novas no construtor: `g_rocha` (rocha facetada), `fio`, `poste_gato`, `CasaAlma` (vida em todas as casas).
- Favela/Rio A-B: JSON com postes e fios já enviado (o Augusto vê no jogo e comenta).
- Pré-visualização sem Unity: `Ferramentas/remake/prev_mapa_blender.py` (Blender por pip; antes/depois com MAPAS_DIR).
- Pacotes da Asset Store e o PROPS.3D.zip copiados para `Assets/_Recursos` no PC (fora do git). Falta importá-los no Unity.
- Falta: Lisboa/Belém, Clube na sala gigante, Porto 2077, Mecha em ruínas,
  Consultório num hospital, Liberdade, Açores, Lapónia, Dino vs Magma, traçados menos redondos.

## Bloco 33 (21/12/2026, tarde): Galpão vivo, ExpoColgaia, Espectro supervilão, história
- Menu: GALPÃO e LOJA (o Pesadelo saiu; ADM P liga `adm_galpao`). Galpão (`ITMGalpao.cs`): 8 decorações novas, tecla C
  para personalizar (parede, chão, néon, nome), e os pilotos comprados andam livres (`ITMGalpaoNPC`: sentam-se, jogam,
  dançam, festejam). O holograma do Espectro olha sempre para a câmara.
- Fuga do Colégio → **ExpoColgaia** (`Ferramentas/remake/expocolgaia.py`).
- Espectro supervilão: `Ferramentas/remake/espectro_vilao.py` (marca `ev2`) + peça `espectro_gigante` (`ITMDecorMapas`,
  a cabeça segue a câmara com `ITMEspectroOlha`). **O JSON ainda NÃO foi enviado** — à espera do OK às prints
  (correr o script e enviar `ITM_Espectro.json`/`ITM_EspectroAB.json`).
- História: `REMAKE/HISTORIA_IDEIAS.md` (o Espectro é multiversal e entrou no jogo; 5 atos). 3 perguntas por responder.
- No PC do Augusto: 2b de 9 mapas feito pelo Claude (computer use) a 21/12.

## Bloco 34 (21/12/2026, noite): o Claude no PC do Augusto — recursos dos zips, testes a jogar, correções
- Ver `REMAKE/TESTE_2026-12-21.md` (o que foi testado, o que se corrigiu, recursos usados e por usar).
- Recursos dos zips: casas reais na Favela/Rio A-B (`favela_real.py`), chão real (Outdoor Ground Textures), torres de vigia +
  caixotes no Canyon, prédios no Minhocão (`props_mapas.py`), relevo com heightmaps do Terrain Sample (`relevo_montanhas.py`,
  7 mapas; original guardado em `Ferramentas/remake/relevo_original/`), neve real, água com o shader Simple stylized water.
- Conversores: `props_reais.py` (fbx/obj dos zips), `props_blend.py` (.blend), Editor `ITM > Remake > Exportar modelos dos
  pacotes (.bytes)` (malhas .asset da Asset Store: palmeiras, coníferas, plantas).
- ADMIN CTRL+SHIFT+ALT+F acaba a corrida. O 2b ficou muito mais rápido (malhas gravadas num lote).
- Verificação local: `apt-get install dotnet-sdk-8.0` (sem ele o compilar.sh não apanha erros — foi o que deixou passar um erro).

## Bloco 35 (21/12/2026, 22:20): personagens remodeladas (Opus 5.6) — estilo APROVADO pelo Augusto
- **Paulo "junção" aprovado**: cabeça redonda, orelhas, olhos, sobrancelhas, boca, bigode e barba do ORIGINAL; cabelo, roupa,
  braços, mãos, acessórios, calças e sapatilhas esculpidos de novo. Estudo em `Ferramentas/remake/estudo_personagens/`
  (`junto.py` = malhas por SDF + marching cubes; `cena2.py` = comparação no Blender com o modelo do jogo, lido do
  `ITMElencoHD.cs`; os caminhos usam `/home/claude/paulo56/`). NADA disto está no jogo.
- TAREFA A (por fazer): remodelar as 30 bases + 60 skins mantendo do original SÓ cabeça, olhos e boca. Entregar um ZIP com a
  comparação 5.5 / 5.6 de cada personagem e das suas 2 skins. Só entra no jogo o que o Augusto aprovar.
- TAREFA B (por fazer, no fim): refazer do zero os karts LENDA, também com comparação 5.5 / 5.6 e aprovação antes de entrar.
- Depois de aprovado: dividir pelas articulações do ITMRig, versões prata/ouro/possuído/equipas, sentar no kart, emotes.
- ORDEM: primeiro testar os mapas a jogar e corrigir, depois o 2b final com todos, depois A e B.

## 36. Noite de 21 para 22/12 (Opus 5.6) — ESTADO (atualizado 23h50)
**Causas encontradas**: a câmara das corridas não era "MainCamera" (sem pós-processamento, sem chuva visível); "kloofendal" ≠ nome do ficheiro
(15 mapas sem céu fotográfico); as malhas em cache eram destruídas ao abrir outra cena (mapas do 2b sem adereços).
**Feito**: `ceus.py` (23 céus de mapas + 5 das horas/chuva), `fachadas.py` + `predios_novos.py` (5480 `g_predio`), `luz_pinheiros.py` (luz, pinheiros),
plantas dos pacotes (`plantas_pacotes/`, ficheiros `kr_*pk_*` SÓ no PC do Augusto: licença; no .gitignore), paleta única das cores lisas, `ITMTransparencia`,
manchas macias em vez de bolas, `passeio` (calçadão), HUD das A-B. `VersaoConstrutor = 10`.
**A correr**: 2b com todos os mapas (Unity). **A seguir**: pull (calçadão novo obriga a refazer a Favela), piloto de testes em tudo (plano.txt), ver fotos, corrigir.
**Tarefa A** (personagens 5.5 vs 5.6): `personagens_56/refaz.py <id>` esculpe, `cena.py <id>` faz a imagem de comparação. NADA entra no jogo sem o Augusto aprovar.
**Tarefa B**: karts LENDA de raiz — por começar.
**Quota**: há uma mensagem agendada para a 01h41 para retomar; se acabar outra vez, espera pelo Augusto.

### 36b. Ponto às 01h10 de 22/12
- 2b com os 34 mapas feito (versão 10) e o piloto de testes está a correr todos (`relatorio.txt` + fotos em `Assets/_Recursos/Extra~/teste`, folhas em `folhas/`).
- Já vistos e bem: Favela, Rio A-B, Porto, Porto A-B, Colgaia, Canyon, Canyon A-B, Mónaco, Mónaco A-B, Natal, Batalha, Arena, Espectro, Espectro A-B.
- Commit por puxar no PC: explosões novas, nuvens antigas apagadas a sério, zonas de 130 m (`VersaoConstrutor = 11` → **o 2.º 2b, que é o que o Augusto testa**).
- Sítios onde o piloto encravou 1 vez: Rio A-B (amostra 1593), Porto A-B (819 e 1676), Mónaco A-B (797).
- Ordens ao Unity sem rato: escrever `atualizar`, `mapas` ou `volta` em `teste/ordem.txt`. O áudio do Unity está em MUTE a pedido dele (de noite).
- Tarefa A: `refaz.py` feito para as 91; `cena.py` a fazer as imagens em `/home/claude/chars/img_<id>.jpg`; falta o zip.

### 36c. Ponto às 03h30 de 22/12
- 2.º 2b (versão 11) feito e testado: 34 voltas completas (tabela em `REMAKE/TESTE_2026-12-21.md`; Evereste passou de 78 resgates para 1).
- Versão 12 (scripts `evereste_montes.py`, `arvores_fogo.py`, `deserto.py`, `clube_casas.py`, `faixa_itm.py`, `parede_pizzaria.py`; malhas `PicoMalha`, `GeloMalha`,
  `CristalMalha`, `FogoMalha` em `ITMDecorGenerico.cs`; tipos novos `g_monte`, `g_montneve`, `g_gelo`, `g_fogo`).
- **Tarefa A pronta**: zip com 30 folhas (base + 2 skins, 5.5 vs 5.6). **Tarefa B pronta**: 24 karts LENDA de raiz (`Ferramentas/remake/lendas_56/`, `cena_k.py novo|velho <kart>`),
  zip com 24 folhas. AMBAS à espera da aprovação do Augusto; não há nada delas no jogo.
- Depois de aprovar os karts: exportar com `exportar()` (blender_comum), pôr as cores novas em `ITMEstiloNovo` (materiais com nome novo), broca separada (`K.broca`), rodas novas.

### 36d. Ponto às 05h45 de 22/12
- 2b final (versão 12) feito nos 34 mapas e testado; modos, menus e Galpão testados e corrigidos (lista no fim de `REMAKE/TESTE_2026-12-21.md`).
- Novo no piloto de testes: 5.º número do `plano.txt` = modo (1 taça, 2 contra-relógio, 3 série, 4 fruta).
- À ESPERA do Augusto: aprovar personagens (zip A) e karts LENDA (zip B); as 3 perguntas da história (`REMAKE/HISTORIA_IDEIAS.md`).
- Próximo: juntar as peças dos karts (desempenho nas A-B); árvores verdes no fim do Rio de Lava destoam.

## 37. 22/12, tarde (Opus 5.6) — KIT 5.6 em tudo
**Pedidos**: 54 capturas + vídeo + 21 modelos do Sketchfab + referências LEGO Star Wars. 5 mapas apagados (Fuga às Aulas, Mónaco A-B, Neo-Porto, Ponte 25, Templo da Aura) → 29 mapas.
- **Cenário** `Ferramentas/remake/kit56/`: `k56.py` (construtor de malhas), `faz.py` (todas as peças) e DEPOIS `poupa56.py` (tira traseiras e refaz as leves `_l`), `mapas56a/b.py` (29 mapas), `obst.py` (obstáculos
  únicos `ob_<mapa>_<tipo>`), `galp56.py` (peças `gal_*` do galpão, garagem e menu). No mapa: `g_kr:<peça>` e `gigante:<id>`. `VersaoConstrutor = 13`.
- **Personagens** `personagens_56/`: `refaz.py <ids>` → pickle, `exporta.py <ids>` → `Resources/ITM_Pers56/<id>.bytes` (malha com pele, ~15 mil triângulos), `ITMPele.cs`, shader `ITM_Vivo`. Todas menos 14, 21, 55, 56, 66, 67.
  Depois de mudar o elenco: `Ferramentas/arruma_elenco.py` (corre sozinho no fim do `personagens_hd.py`).
- **Karts** `lendas_56/exporta_k.py <kart>` → níveis 1 a 5 + rodas. `--prev x.jpg kart` faz a folha (um kart de cada vez: o Blender rebenta com muitos).
- **Cartas, cabeças, retratos, fotos, ícones da loja**: ordem `estudio` (teste/ordem.txt) fotografa tudo no Unity para `teste/estudio/`; `Ferramentas/remake/retratos56.py PASTA` monta as imagens.
- **Menu** `ITMMenuCena.cs` (elenco 3D nas rochas) + barra de ícones em `ITMMenuPrincipal.Itens`; **pausa** `ITMPausa.cs`; arte em `Ferramentas/remake/menu/arte_menu.py`.
- **Galpão = centro do jogo**: `ITMGalpao.Origem`, `Patio()` (portas 0–5 biomas, 10 corrida livre, 11 amigos), `Trocar()` (troca de corpo), `Loja()`, banda, salto duplo, setas rodam a câmara.
- **Poças/gelo**: `ITMCondicoes.PorPocas` (chuva 18 ou 48 nas A-B; neve 22 ou 60; −10 km/h e −45 % de aderência durante 0,8 s, menos nos karts LENDA).
- Santos After Hours → **Santini Elegantini** (id 52).
- **Fluidez**: sonda (`teste/sonda.txt`) → sombras 2048 no ALTO e SSAO depois da cena (`ITMGraficos.Aplicar`, `Default_PipelineAsset_ForwardRenderer`): Mónaco 24 → 38 fps, 25 de Março 21 → 34.
- As malhas `Estrada N` são *static*: em jogo o MeshFilter vem junto e NÃO se lê; usar o MeshCollider.
- `exporta.py` volta a chamar o `prep()` para declarar as cores novas (sem isso saem cinzentas #C0C0C0).
- Ao testar no Editor, nunca deixar a caixa de pesquisa da Hierarchy em edição: prende o teclado e o jogo não recebe teclas.
- Falta: cartas das versões (prata, ouro, possuído, equipas) para as skins 39 a 90 (usam a carta normal). Testes: `REMAKE/TESTE_2026-12-22.md`.

## 38. 22/12, noite (Opus 5.6) — feedback das 20:38 (17 capturas)
- **Colégio de Gaia = o da RUA PÁDUA CORREIA (não é o Colégio NOVO de Gaia).** Mapa feito de raiz em `Ferramentas/remake/kit56/mapas23.py colgaia()` com peças de `colegio56.py` (fachada da rua, 166, mural, pátio em U, corpo com escadaria, `cg_tunel` = corredor do Setor D, capela, ExpoColgaia).
- **Mapas refeitos** (`python3 mapas23.py <nome>`): colgaia, monaco (ordem real das curvas e porto a nascente), pizzaria (planta da FNAF 1; mascotes de desenho nosso), arena (topos abertos, LED, bairro com lojas), batalha (selva/forte do Dino contra terras do Magma, UM gigante de cada), gaia (Ribeira de Gaia), porto (por cima do mapa atual: Jardim do Morro e catenária), mechaespectro (NOVO: `ITM_MechaEspectro`). Peças em `pecas23.py`, gente em `gente56.py`, planta vista de cima: `planta56.py`.
- **Regra de sítios**: cais, caves e rabelos = Gaia; ponte, metro e Jardim do Morro = Porto.
- `prev56.py` mostrava tudo AO ESPELHO até às 21:00 (corrigido): textos e bandeiras têm de se ler bem na pré-visualização.
- **Menu**: céu `Ferramentas/remake/ceu_menu.py`; `ITMMenuLuta` (Dino contra Magma, ciclo 9,2 s), `ITMMenuGigante` (Espectro), Paulo = pose 7.
- **Galpão**: `Bairro()` = o que se vê à volta do pátio (`gx_fora`, `gx_canto`, casas, lojas, gente); uma música só.
- **Danças**: 12 novas em `Ferramentas/remake/dancas/` → `dancas.bytes`; o chão é respeitado em todas (`SubirAoChao`).
- Paulo ao estilo do Claude (só imagem, fora do jogo): `/home/claude/paulo/paulo.py`.

## 39. 22/12, depois das 22:11 (Opus 5.6) — pizzaria roxa, arena, obras no galpão e loja nova
- **Pizzaria v3** (`mapas23.py pizzaria()`): 404 x 330 m, 13 salas, pista de 1621 m toda de alcatifa (`Favela/Texturas/alcatifa.png`, feita por `Ferramentas/remake/alcatifa.py`). Peças novas: `pz_premios`, `pz_estante`, `pz_estrelas`.
- **Arena** (`arena()` + `arena56.py`): `ar_cobertura` (moldura branca inteira, sem colisor), `ar_facha`, `ar_facha_tunel` (a pista passa lá), `ar_parque`, `ar_comboio`, `ar_campo5`. Só letras "ARENA": sem emblema nem marca do patrocinador.
- **Galpão · obras** (`ITMObras.cs`): 7 categorias (4 estruturas, 11 paredes, 8 chãos, 4 tetos, 4 portões, 8 néons, 3 luzes); a 1.ª de cada é grátis. Tecla **C** = painel à direita. As estruturas são as malhas `kr_ge_*` (`movel56.py`), com 1.º andar a 4,4 m e colisores em `Mezanino()`. A ordem das listas fica no save: opções novas só no FIM.
- **Galpão · arrumar** (tecla **R**): `Pegar/Arrumar/Largar`; posições em `ITM_GPos_<id>`, arrumos em `ITM_GGuard_<id>`; Q/E rodam 15°, peças de parede (`DeParede`) encostam à parede e sobem/descem com a roda do rato.
- **23 móveis novos** `kr_gm_<id>` (`movel56.py`, `ITMGalpaoMoveis.Novo`). Um móvel novo = módulo `gm_<id>` + linha em `ITMGalpao.Decos` (o último número é o raio que ocupa).
- **Loja** (`ITMLojaUI.cs`): DESTAQUES (8 por dia, −25 %), SKINS, EMOTES, KARTS, MÓVEIS, OBRAS. Compra-se com 2 cliques. Preços: `REMAKE/LOJA_PRECOS.md`, gerado por `python3 Ferramentas/remake/precos_loja.py` (correr depois de mudar um preço).
- A Coroa estava à venda por 86 joias por engano (a raridade dela tinha mudado): voltou a só se ganhar.
- **Chão dos mapas**: até às 22:00 só aparecia a 1.ª das 4 texturas do terreno (o `TerrainData` era gravado depois do alphamap). Corrigido em `ITMConstrutorMapa.Terreno()`; obrigou a refazer todos os mapas.

## 40. 23/12, manhã — decisões da história e das alturas
- Biomas: Porto, **Brasil, Atlântico Norte**, Faroeste, Riviera, Espectro. As estrelas guardadas usam o número ANTIGO (`ITMHistoria.Guarda(b)`): não escrever `ITM_H_*` com o `b` direto.
- Alturas por família em `ITMClasses.Altura(id)` (1,50 / 1,62 / 1,75 / 1,35 m), no galpão e no pódio.
- História: a ideia da manhã foi SUBSTITUÍDA à tarde (Team Dino contra Team Magma, 7 capítulos, 30 mapas): ver `REMAKE/HISTORIA.md`. Só proposta, nada no código.

41. **HISTÓRIA NOVA (23/12, à noite).** 6 capítulos, 30 mapas (ver `REMAKE/HISTORIA.md`; lugares decididos pelo Augusto). Um só ecrã de mapa (`ITMHistoriaUI.MostrarMapa`), cenas faladas (`ITMHistoriaCenas`), batalha final em 3 rondas (`ITMEspectroFinal`), equipas 15 contra 15 (`ITMEquipas.Casa`), estrelas guardadas pelo nome da cena (`ITM_H2_...`: as antigas recomeçam; personagens, karts, moedas e joias ficam). Fundos: `Ferramentas/capitulos_fundos.py`. **Nada disto foi ainda visto no Unity.** POR FAZER: neve nos Açores, Canyon e Desfiladeiro; garagens próprias da Guerra no Espaço; feedback das prints do Augusto.

42. **KARTS NOVOS E 7 BIOMAS (23/12, 22h).** 6 karts de raiz com os 5 níveis (`Ferramentas/remake/lendas_56/lendas56d.py`: mecha, senna, motaneve, limpaneves, maca, sombras; exportar com `exporta_k.py <kart>`); saíram a Fórmula e a Abóbora = 28 karts, 4 por bioma. Coroa: 60 joias, ~7 070 moedas até LENDA, obrigatória no último duelo (`ITMHistoria.FaltaCoroa`). Corrida livre: velocidade igual (`KmhLivre`). `ITMHistoria.Plano` tem os 35 mapas; `Biomas` só os que existem no `ITMMapas` (os outros entram sozinhos quando forem feitos). Variante da equipa de origem vem de graça com a personagem. **Por ver no Unity.** POR FAZER: mapas Aeroporto, Sambodromo, LagoGelado, Degelo, GrutaGelo (traçado da Descida), PortoRuinas, PaulistaRuinas, ColegioRuinas, PortoSeguro; Desfiladeiro atacado; jumpscare do Animatronic; Dyaze + Deus da Morte e final novo; Vírus, Makene, Tiago, Vaz.; personalizável.

43. **NOITE DE 23 PARA 24/12.** O que o jogador nota está em `REMAKE/REGISTO.md` (registo para a simulação dos 100: acrescentar no fim de cada sessão). Para quem mexe:
- **Testar sem mãos:** escrever `_Recursos/Extra~/teste/guiao.txt` e pôr `guiao` em `ordem.txt` (`ITMGuiao.cs`: cena, espera, foto, vista, pista, faz, pref, filme, objetos, grupo). `grupo` faz as imagens da pausa (`ITM_UI/Fundos/pausa_<bioma>_d|_m.png`).
- **Corpo:** `ITMAndar.cs` (andar, correr, sentar) e `ITMGalpaoCaminho` (caminhos). **Danças:** `Ferramentas/remake/dancas/dancas2.py`, gravar com `danca.py gravar`.
- **Céus:** `ceus.py [mapa]` e `ceus.py HORAS`; precisam dos VDB do Augusto em `/tmp/v`.
- **Cenário por cima do JSON (repetíveis, cada um tira o seu antes de voltar a pôr):** `alma56.py` (marca `al`), `destroi56.py` (`de`), `pizzaria_sala56.py` (`pi`). Depois: 2b no Unity.
- **Galpão:** `ITMGalpaoRua.cs` (ruas), vistas das janelas em `ITM_Teste/vista_<rua>.jpg`.

44. **24/12.** Shaders em `Resources/ITM_Shaders/`: `ITM_Parede` (texturas sem normal map: `_Relevo`, `_Rugoso`), `ITM_Folha`, `ITM_Vivo` (pele), `ITM_Nevoa` (passagem "ITM Nevoa" no URP, instalada por `Editor/ITMNevoaInstalar.cs`; densidade por mapa em `ITMNevoa.DoMapa`, `ITMEspelho.cs`). Água: `Shaders/SimpleWaterURP.shader`.
- **Pilotos 91–94:** peças em `Ferramentas/personagens_novos4.py`, bola/meias/veias de lava no `prep()` e no `faz()` do `refaz.py`. As tabelas por piloto usam `ITMSkins.Linha(id)` (91 → linha 39). As fotos dos colegas NÃO entram no repositório.
- **Estúdio só de alguns:** ids em `teste/estudio_ids.txt` (apagar o conteúdo não chega: sem o ficheiro faz todos). Depois `retratos56.py PASTA oque ids` e `icones_rk.py poderes`.
- **Peças do circuito:** `kit56/circ56.py`; acampamento: `kit56/ba56.py`.

45. **24/12, tarde.** `Ferramentas/remake/personagens_56/deuses56.py`: peças esculpidas à mão (cabelo por madeixas, auréolas, correntes, lava, capas, pixels) dos ids 92–97; ver com `prev_deus.py 94` (sai em `/tmp/deus_94.jpg`), depois `refaz.py` e `exporta.py`. As cores são `letra_cor1-cor2` (degradê pelo V).
- **95 Vírus** é base; **96 Dyaze Original** e **97 Deus da Morte** são skins do 94. As tabelas usam `ITMSkins.Linha(id)`. O 97 só se ganha (`ITMHistoria.DeusDaMorte`) e entra na 3.ª ronda final (`ITMEspectroFinal.DeusDaMorte`).
- Auras novas `AuraFogo` e `AuraVirus` em `ITMEfeitos`, postas em `ITMPele.Vestir`.
- `ceus.py`: `SEM_ROSA` tira o cor-de-rosa às nuvens. Guião: comandos novos `manda`, `clica` e `campo`.
- **Por ver:** nomes no online (precisa de 2 PCs), a última ronda do Espectro jogada até ao fim, o espelho da água no ULTRA visto de perto.

46. **25/12.** `ITMCortina.cs`: usar `ITMCortina.Cena(nome)` em vez de `SceneManager.LoadScene` e `ITMCortina.Fazer(() => {...})` para trocar de ecrã. Obstáculos do Colégio: `Ferramentas/remake/colgaia_andebol.py` (corre por cima do JSON, marca `an`) + modelos `ob_Colgaia_*` em `kit56/obst.py`.
- `ITMMapas.Lista` já vem pela ordem da história; `ITMMapas.Capitulo(cena, out lugar, out total)`. O modo 3 VOLTAS do free play juntou-se à CORRIDA (modo 1 fica saltado).
- Ids 94–97 sentam-se pelo molde do piloto 93 (`ITMSentar`), com a capa encolhida (`ITMPele.CapaSentada`). Guião: comando `nokart nome kart ids...`.
- **LENDAS 5.7 = PROPOSTA, NÃO ESTÃO NO JOGO.** `Ferramentas/remake/lendas_57/` (`chapa.py` = motor de carroçarias; `cena.py kart...` = fotos). Esperar pela aprovação do Augusto antes de exportar.

47. **OS 9 MAPAS QUE FALTAVAM (25/12, tarde).** Criados e testados no Unity a 28/12 (`pista_livre.py ITM_X` avisa de peças na estrada).
- Mapas: `Ferramentas/remake/kit56/mapas35.py nome` (portoruinas, paulistaruinas, colegioruinas, grutagelo, lagogelado, degelo, aeroporto, sambodromo, portoseguro). As 3 ruínas e a gruta copiam o JSON do mapa original: se o original mudar, voltar a correr.
- Peças: `ruinas56.py` (`ru_*` = prédios existentes partidos), `pecas35.py`, `pecas35b.py`; estradas `texk35.py`; céus `ceus.py <Nome>`.
- Desfiladeiro atacado: `ITMAtaque.cs` (só na história, última ronda). Susto da Pizzaria: `ITMHistoriaCenas.Susto`.
- Obstáculos por mapa em `ITMObstaculo.EstilosAB`; câmaras das fotos em `ITMFotosMapas.Sitio` (escolhidas sem ver: confirmar).

48. **28/12. LENDAS 5.7 no jogo: só os 10 aprovados** (colegio, trono, treno, motaneve, vulcao, fusca, diligencia, jdm, nave, coroa). Os outros 18 do `lendas_57/` NÃO entram.
- `lendas_57/exporta57.py kart...` exporta só o nível 5 e avisa de peças soltas e do volante a tocar; `ver57.py saida.jpg kart...` mostra os .bytes como vão para o jogo.
- NÃO voltar a correr `lendas_56/exporta_k.py` nestes 10: escreve por cima do nível 5. O banana continua no 56 (`ANT14` = só o LENDA).
- Vidro transparente = submalha `vidro_claro` (`ITMEstiloNovo.Vidro`).
- Ordem nova em `ordem.txt`: `fotos` (fotos só dos mapas do `mapas.txt`, sem janelas). Testar o ataque na corrida livre do Editor: guião `pref ITM_TesteAtaque 1` (tirar no fim com `x`).
- `ITMPista.Avanco` nas pistas A-B vale perto de 1 na grelha de partida (fica antes da amostra 0): esperar que baixe antes de o usar.

49. **28/12, noite. TEXTURAS NOS LENDAS (no jogo: colegio, trono, jdm, diligencia).** Os outros 6 continuam lisos até o Augusto aprovar as imagens.
- O tipo de material vai no alfa da cor de cada vértice (255 - 8 x tipo; lista no bloco TEXTURA do `ITM_Vivo.shader`). Texturas: `Resources/ITM_Shaders/ITM_TexKart.bytes` (9 camadas de 512, feitas por `lendas_57/tex_jogo.py`), carregadas em `ITMEstiloNovo.TexKart()`. Se faltar, os karts ficam lisos como antes.
- Exportar: `lendas_57/exporta58.py kart...` (NÃO usar o 57 nestes 4: perde a textura). Tipos por kart no dicionário `ESP`.
- Ver sem Unity: `lendas_57/ver58.py saida.jpg kart...` corre o próprio shader sobre os .bytes. Compilar um shader sem Unity: `Ferramentas/compilacao/shader_dxc.py ficheiro.shader` (ler o cabeçalho).
- **PROPOSTA, NÃO ESTÁ NO JOGO:** personagens com roupa em camadas, cabelo e caras em `Ferramentas/remake/personagens_57/` (`pers57.py id`; caras = `rosto58.py`, cabelo = `cabelo58.py`). O Augusto recusou as bocas escavadas e realistas (`rosto57.py`): quer cartoon, com a boca por FORA da cara. Dino e Animatronic ficam como estão. O Vulcão fica em metal.
- **Por ver no Unity:** os 4 karts com textura e os fps com 12 LENDAS na pista.

50. **28/12, 23h. TEXTURA EM TODOS OS KARTS.** No jogo: os 10 LENDAS 5.7 (aprovados). **À espera do Augusto (não estão no jogo):** os outros 18 LENDAS e os níveis 1-4 dos 28.
- Tipos de material por nome e por kart: `lendas_57/tipos.py` (L1 cartão 17, L2 chapa 16, L3 tinta gasta 18, L4/L5 como são). Escamas = 23 (camada 9).
- Para os meter no jogo depois do sim: `python3 niveis.py <pasta> kart...` (28 menos trono, vulcao 1-4, dragao, ninja) e `python3 antigos.py <pasta>` (esses), e copiar os .bytes da pasta para `Resources/ITM_Teste/`. A forma não muda, só o alfa das cores.
- As rodas toon dos níveis 1-4 passam a textura sozinhas (`ITMEstiloNovo.RodaViva`) quando o kart a tem.
- Folhas de imagens com o shader do jogo: `ver58.py` (variável PRONTO = pasta dos que ainda não entraram).
- Por fazer: ícones da loja/garagem com textura.

51. **30/12. TODOS OS KARTS APROVADOS E NO JOGO** (28 karts x 5 níveis, com textura) e ícones novos da loja (`lendas_57/icones58.py`). Falta ver no Unity: rodas dos níveis 1-4 (`RodaViva`), Dragão LENDA com escamas e fps.
- Personagens: aprovados só o Paulo e o Magma, e as expressões. A fazer: todas as outras em imagens (`personagens_57/`), para o Augusto aprovar.

52. **30/12. PERSONAGENS 5.9 (proposta, NÃO estão no jogo): 91 feitas, em 8 folhas numeradas + Santos e MJC em grande.** `personagens_57/`: `todos57.py` (construtor geral), `penteado59.py` (cabelo numa só massa esculpida; caracóis), `folhas59.py` (folhas). Correr: `SO=depois VIS=f PERTO=1 python3 pers57.py <ids>`.
- Já aprovados: Paulo e Magma. Dino e Animatronic ficam os originais. PNG/JPG/GIF ficam como estão (são imagens).
- Santos: só caracóis, corpo 16% mais estreito, calças largas rasgadas. MJC: cabelo comprido ondulado, sem peças soltas.
- Depois da aprovação: exportar as aprovadas para `ITM_Pers56/<id>.bytes` (≤15 000 triângulos), com tipos de textura no alfa, e as 10 expressões.
