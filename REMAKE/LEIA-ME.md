# ITM Kart REMAKE — passo a passo e guia do ramo `remake`

O remake vive no ramo **`remake`** do `ITM-KART-V0` (Unity 6.3 = 6000.3.29f1, URP 17). A V1 (`main`) e a V2 (`v2-unity6`)
continuam intactas. Este ficheiro substitui a antiga "bíblia do remake": quando uma decisão mudar, muda-se aqui.

## Abrir o remake no Unity
1. GitHub Desktop: **Current branch → `remake`** (de preferência num clone numa pasta própria, ex. `ITM-KART-REMAKE`).
2. Unity Hub: abre a pasta com o **6000.3.29f1**.
3. Menus, por esta ordem:
   1. **ITM > Remake > Preparar recursos** (texturas Poly Haven, céus HDRI — só da primeira vez);
   2. **ITM > Jogo > 2b** (refaz os 34 mapas com a versão nevada e tira as fotos de todos);
   3. se alguma foto ficar estranha: **ITM > Jogo > 6. Tirar fotos dos mapas**.
4. Se o Unity abrir em modo seguro ou der erros: manda o `Editor.log`
   (`C:\Users\<nome>\AppData\Local\Unity\Editor\Editor.log`).

## O que testar primeiro
- **Condução nova** (ver abaixo). `CTRL+SHIFT+ALT+D` no menu troca para a condução antiga, para comparar.
- **Itens**: roleta de 1 s ao apanhar a caixa; segurar **E** com nata/bola/óleo deixa o item atrás do kart (protege de um
  golpe); soltar a carregar em **trás (S)** atira a nata/bola para trás.
- **Poderes** (mapas A-B): os 30 pilotos base têm um poder só deles (tabela abaixo).
- **Neve**: escolher CLIMA = NEVE em qualquer mapa (chão branco, neve nos telhados, montes na berma, água gelada).
- **Interface nova** em todos os ecrãs (o fundo do menu principal é o único que ficou igual).
- **Taças novas** (6) e eventos da semana nos mapas novos.

## Condução nova (`ArcadeKart.MoverRemake`)
Pesquisa: Mario Kart World (salto carregado, deslizar pelas paredes) e controladores arcade que mandam na velocidade em
vez de simular pneus. A velocidade divide-se em **frente**, **lado** e **cima** (no plano da estrada).

| O quê | Como funciona | Números |
|---|---|---|
| Acelerar | curva do kart (igual à garagem) | descidas dão 75 % da gravidade, subidas tiram |
| Virar | rapidez de rotação própria | 28 × Steer °/s × curva (25 % parado → 100 % a 40 % da velocidade → 74 % a fundo). Kart ITM (Steer 3,8): ~106°/s a meio, ~79°/s a fundo |
| Aderência | a velocidade de lado some-se | 14 × Grip por segundo (chuva ×0,8, neve ×0,65); a derrapar 2,8 |
| Drift | SHIFT a virar: saltinho de 3 m/s, sentido fixo | virar para dentro aperta (100 %), para fora alarga (62 %); mini-turbo de 3 níveis do ITMConducao |
| Salto carregado | segurar SHIFT a direito ≥ 0,3 s e largar | salta 5,5–8,5 m/s; ao aterrar: +3 m/s e turbo de 0,7 s; virar enquanto carrega = drift |
| Paredes | de raspão (< 60°) desliza; de frente ressalta | guarda 94 % / 35 % da velocidade |
| No ar | 35 % da viragem | — |

## Pilotos (30 bases + 60 skins = 90)
- Bases: os 24 antigos + **Guna do Porto** (deixou de ser skin do Cria) + **O Doutor (34)**, **Prepúcio Lopez (35)**,
  **Aurélio Supremo (36)**, **Francisco Moedas (37)**, **Yumi Hoshino (38)**. Indian Pride (7) continua fora do jogo.
- Skins: 2 por base (`ITMSkins.Grupos`), ids 2, 4, 6, 9, 19, 24, 32, 33 e 39–90. As skins usam o poder, a raridade e o peso
  da base; compram-se com joias.
- Modelos: `Ferramentas/personagens_hd.py` + `Ferramentas/personagens_remake.py` (gera o `ITMElencoHD.cs` — nunca editar o .cs).
- Cartas, retratos e cabeças no estilo novo: `Ferramentas/remake/cartas_rk.py` (versões prata/ouro/possuído/equipas só das bases).
- Emotes exclusivos: ids 34–90 em `ITMEmotesRK.cs` + `ITMEmoteFXRK.cs`.
- Vozes das bases novas: por fazer (o Augusto trata). As skins usam a voz da base.

## Poderes (um por base, `ITMPoderes` + `ITMPoderesRK`)
| Base | Poder | O que faz |
|---|---|---|
| Paulo | CAMISA DO BAIANO | escudo 6 s que devolve o golpe |
| Kuma | IPPON | atira o kart da frente para trás de ti |
| Animatronic | SUSTO DA MEIA-NOITE | onda de 12 m + turbo |
| Dino | OVOS EM ÓRBITA | 3 ovos à volta 12 s + 10 % vel. |
| Team Dino Guy | LASER DA EQUIPA DINO | raio de 80 m à frente |
| Mourão | FORNADA | 3 natas, uma para cada kart da frente |
| Jhonny B. | TROCA DE LUGAR | troca com o kart da frente (≤ 40 m) |
| Santos | STARBOY | modo lenda 3,5 s |
| Magma | RASTO DE LAVA | turbo 3 s com lava atrás (9 s) |
| .PNG Guy | FUNDO TRANSPARENTE | intangível 5 s |
| MJC | FALTA DE MATERIAL | os 3 da frente −40 % 2,5 s |
| Francesinha | TORNADO PICANTE | tornado de 60 m |
| João o Sujo | NUVEM DE MOSCAS | trovoada a 10 m durante 8 s |
| Vicente | CARTÃO DOURADO | item forte ao calhas + 4 moedas |
| Hélder | DESCIDA DE SKI | 3 turbos com escudo |
| Espectro | TEMPO PARADO | os outros em câmara lenta 3 s |
| Cria do Rio | CHINELADA EM CADEIA | acerta no da frente e salta para o seguinte |
| Guna do Porto | MARTELADA DE SÃO JOÃO | roda quem está a 7 m e rouba 2 moedas a cada |
| Mentelisa | HIPNOSE | os 3 da frente aos ziguezagues 4 s |
| Dragão Azul | SOPRO AZUL | voa 6 s |
| Gavião | VOO RASANTE | mergulha à frente do kart da frente |
| Coxinha | CROCÂNCIA | coxinha gigante a rolar 5 s |
| Paula | CARACÓIS | bolha íman 6 s |
| Mei Vox | NOTA ALTA | cone de som de 35 m à frente |
| Rui Turbo | PIT STOP PERFEITO | arranja o kart + 1,5 s imune + turbo |
| O Doutor | CONSULTA MARCADA | zona verde de 6 m atrás, 10 s |
| Prepúcio Lopez | TERRAMOTO DE SALSA | o chão abana a 16 m |
| Aurélio Supremo | AURA MÁXIMA | aura de 9 m, 6 s, afasta os karts |
| Francisco Moedas | MOEDAS FALSAS | +3 moedas e 5 armadilhas atrás |
| Yumi Hoshino | PÁGINA EM BRANCO | apaga os itens dos 3 da frente |

## Itens das caixas (circuitos)
- **Quando se ganha o quê**: conta a posição **e** a distância ao 1.º (`ITMItens.SortearPara`): a 260 m do líder recebes
  itens de quem vai em último, mesmo que vás em 4.º. Em 1.º só itens de defesa/leves.
- **Como se usam**: roleta de 1 s; nata, bola e óleo seguram-se atrás; nata e bola podem ir para trás; os bots em 1.º atiram
  para trás.
- Ícones novos: `Ferramentas/remake/icones_rk.py` · Sons novos: `Ferramentas/remake/sons_rk.py` (sintetizados).

## Mapas (34)
- 21 de 3 voltas e 13 A-B; texturas Poly Haven; versão nevada de todos; condições (clima, hora, espelho).
- Ferramentas (correm por cima dos JSON, por esta ordem): `mapas_remodel.py` → `mapas_novos_remake.py` → `preencher.py`.
  **Não** voltar a correr os geradores antigos de raiz.
- Reino do Espectro em 3 fases (`ITMEspectroFases`). Música: as gerais repetem nos mapas novos (o Augusto trata).
- Taças A-B: as 5 de sempre + GAIA, SÃO PAULO, ORIENTE, HIMALAIA, FUTURO, ALARME (o Espectro continua a ser a última).

## Interface "RETA"
| Papel | Cor | Onde |
|---|---|---|
| Noite | `#12142A` | fundos, texto dos botões, contornos |
| Painel | `#1E2240` / `#232842` | painéis |
| Menta | `#2EE6A6` | ação principal (`ITMUI.Laranja`) |
| Coral | `#FF5C7A` | destaques (`ITMUI.AzulTurbo`) |
| Faixa | `#FFE14D` | seleção (`ITMUI.Amarelo`) |
| Texto | `#F2F3FF` / `#C9CCF2` | texto e texto secundário |

- Letras: **Bungee** (títulos ≥ 50) e **Barlow Condensed Bold** (o resto), licença OFL em `Resources/ITM_Fonte`.
- Formas: botões inclinados com sombra dura na diagonal; painéis com os cantos cortados e aresta da cor do ecrã; fundos
  com faixas de estrada na diagonal. Peças: `Ferramentas/remake/ui_rk.py`.
- Os nomes das cores no código (`Laranja`, `Azul`...) ficaram para não mexer em ~430 linhas; as cores são as novas.

## Bloco de 18–19/12/2026 (pedido das 19:45)
| O quê | Onde | Notas |
|---|---|---|
| Karts LENDA com peças próprias + traço de condução | `ITMLendaRK.cs` | coroa a flutuar (Trono/Coroa), asas (Dragão), anéis (Nave), vela (Rabelo), aileron (JDM/Fórmula)…; néon por baixo, rasto e chamas nos escapes. Traços: ex. Tanque guarda 100 % nas paredes de raspão e empurra +40 %; JDM carrega o mini-turbo 25 % mais depressa; Nave vira no ar 100 % (normal 35 %). Só no nível LENDA e fora do online. O texto do traço aparece na garagem. |
| CADERNETA (conquistas + missões) | `ITMCarreira.cs` (dados + ecrã), `ITMMissoes.cs`, `ITMConquistas.cs` | 18 categorias × 5 medalhas (BRONZE→LENDA); 41 feitos (10 novos, 31–40); missões por personagem BASE, 5 cada (PODER e MESTRE novas), título «FÃ N.º 1 DE …». Botão no menu, separador no perfil. |
| Títulos com raridade | `ITMProgresso.RaridadeTitulo` | COMUM / RARO / ÉPICO / LENDÁRIO / MÍTICO, com placa da cor. |
| Cartão de batalha | `ITMCartaoBatalha.cs`, fotos em `Resources/ITM_UI/Fotos` (`Ferramentas/remake/fotos_rk.py`) | foto de ação do piloto (emote exclusivo, câmara de baixo), placa do nome, placa do título, nível de carreira. Usado na apresentação e no perfil. |
| Mudar teclas | `Karting/.../Inputs/ITMTeclas.cs`, `ITMComandosUI.cs` | Opções > COMANDOS (menu e pausa), por jogador; se a tecla já estiver usada, as duas trocam. |
| Repetição | `ITMReplay.cs` | grava 20×/s; câmaras AUTO/PERSEGUIÇÃO/TV/HELICÓPTERO/RODA; botão «VER REPETIÇÃO» no fim. Só karts (sem itens/efeitos). |
| Fim épico | `ITMFimCorridaEpico.cs` (parte do `ITMFimCorrida`) | câmara lenta na meta (30 % durante 1,6 s), cerimónia lugar a lugar no pódio, do 4.º ao 8.º dos lados. ESPAÇO/clique salta. |
| Tanque LENDA novo | `Ferramentas/estilo_novo/tanque_lenda_b.py` (ligado em `karts_garagem.py`) | O Augusto escolheu: o LENDA antigo passou a **nível 4** (`kg_tanque_4` = o `kg_tanque_5` de antes, igual byte a byte) e o novo é o **LENDA** (23 412 triângulos). Nos outros 23 karts ficaram os LENDA antigos. O Blender corre aqui como pacote de Python (`pip install --break-system-packages bpy`). |
| Público animado | `ITMPublico.cs` | 2 bancadas junto à meta em 16 mapas, só onde há espaço; não aparece nos gráficos BAIXO. |
| Cores antigas | 22 scripts | 109 linhas de UI com cores antigas (verde, azul, laranja) passadas para a paleta RETA. |

## Decisões em vigor
- Karts: não mexer por agora. Online, comandos de ADMIN e modo apresentação: ficam.
- Progressão (história do Dino vs Magma com cutscenes, bosses): conversar antes de fazer.
- Sem atalhos, sem momento postal, sem modo daltónico (por agora).
- O ramo `recursos` do ITM-KART-REMAKE só se apaga depois de o Augusto confirmar no Unity (perguntar antes).

## O que falta (por ordem sugerida)
1. Testar no Unity e afinar a condução nova (números da tabela acima).
2. Esquema dos ecrãs antigos (menu, garagem, história, seleção, loja): cores e formas já são novas, a arrumação ainda é a
   antiga (o menu segue a maquete do Augusto — perguntar antes de mexer). Ecrãs já com esquema novo: caderneta, comandos,
   perfil, repetição, fim de corrida.
3. Vozes das bases novas, música própria dos mapas novos.
4. Progressão e cutscenes (conversa marcada).
5. Karts (ideias em baixo).

## 21/12/2026 — feedback de 20/12
Ver `NovodeChats.md` Bloco 32 (o que foi feito, scripts dos mapas e o que falta). Prints e comentários em
`REMAKE/feedback_2026-12-20/LEIA-ME.md`.

## 21/12/2026 (tarde)
Galpão vivo, ExpoColgaia, Espectro supervilão e história: `NovodeChats.md` Bloco 33 e `REMAKE/HISTORIA_IDEIAS.md`.

## Ideias por decidir
- **Karts novos**: o Augusto tem uma ideia para depois.
- **Modo fotografia** e **hub/loja em mundo aberto**: ver a conversa de 19/12 (por decidir).

## 22/12/2026
Kit 5.6 em tudo, menu e pausa novos, Galpão como centro do jogo: `NovodeChats.md` ponto 37. Testes e fluidez: `REMAKE/TESTE_2026-12-22.md`.
