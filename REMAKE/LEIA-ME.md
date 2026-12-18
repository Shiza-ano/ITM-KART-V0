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

## Decisões em vigor
- Karts: não mexer por agora. Online, comandos de ADMIN e modo apresentação: ficam.
- Progressão (história do Dino vs Magma com cutscenes, bosses): conversar antes de fazer.
- O ramo `recursos` do ITM-KART-REMAKE só se apaga depois de o Augusto confirmar no Unity (perguntar antes).

## O que falta (por ordem sugerida)
1. Testar no Unity e afinar a condução nova (números da tabela acima).
2. Esquema de cada ecrã (posições): a interface já tem as cores, letras, formas e ícones novos, mas a arrumação dos
   ecrãs ainda é a antiga.
3. Atalhos novos nas pistas (ver ideia em baixo), vozes das bases novas, música própria dos mapas novos.
4. Progressão e cutscenes (conversa marcada).
5. Karts (ideias em baixo).

## Ideias por decidir
- **Atalhos**: em vez de os desenhar à mão, gerar "cordas" entre dois pontos da pista onde a distância em linha reta é
  ≥ 35 % mais curta do que pela estrada, sem nada no meio (o `preencher.py` já sabe onde há espaço). Cada atalho fica com
  um risco (terra = −25 % vel., ou rampa que exige salto carregado) e um prémio (caixa de item no fim).
- **Público animado**: barato se forem planos com várias "pessoas" pintadas que saltam (shader de vértice) só nas bancadas
  perto da meta; vale a pena nos mapas de cidade e nos estádios.
- **Momento postal**: um sítio por volta em que a câmara alarga 0,5 s e aparece o nome do sítio real (ex. "PONTE LUIZ I")
  com um carimbo — dá identidade às pistas sem atrapalhar.
- **Karts**: os LENDA valem a pena melhorar visualmente (peças próprias por kart, não só pintura) e dar-lhes um "traço" de
  condução (ex. Tanque: não perde velocidade a bater em paredes; JDM: mini-turbo roxo mais cedo).
