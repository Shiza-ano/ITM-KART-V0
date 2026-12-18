# ITM Kart REMAKE: bíblia do jogo

> Ramo `remake` do ITM-KART-V0. Unity 6.3, URP. Escrito a 18/12/2026.
> Este documento é a referência para tudo o que se faz no remake. Quando uma decisão mudar, muda-se aqui primeiro.

## 1. A ideia numa frase
O ITM Kart refeito como um jogo comercial: **a turma do ITM numa volta ao mundo de kart**, com pistas em sítios reais
reconhecíveis, pilotos em **cartoon de luxo** e uma condução com peso, drift e risco.

## 2. Decisões já tomadas com o Augusto
| Tema | Decisão |
|---|---|
| Motor e gráficos | Unity 6.3, **URP**. Alvo: 60 fps em "Alto" num PC que corre o Fortnite em médio; "Ultra" para PCs fortes |
| Estilo | Personagens: **as do jogo atual, remodeladas** (mais detalhe, roupa, cores, degradês, cabelo) e **10 % maiores** no kart. Cenários com texturas realistas (Poly Haven) |
| Aproveitado do jogo antigo | Online com amigos (salas, modo escola, resultados, revanche), música, sons e vozes, comandos de admin e modo apresentação |
| Tudo o resto | Novo: condução, pilotos, skins, karts, pistas, cenários, HUD, menus e progressão |
| Personagens | Aprovadas **uma a uma** pelo Augusto, com folha dos 4 lados, antes de entrarem no jogo |
| Proporções | As atuais (o Augusto rejeitou um estilo novo a 18/12/2026) |
| Entrega | O resto vai seguido e é entregue quando não houver erros do meu lado |

## 3. Coesão visual (para realismo e cartoon não parecerem dois jogos)
1. **Uma só luz por bioma**: sol + céu HDRI, cor da luz definida por bioma (Porto ao fim da tarde, quente; Lapónia azul).
2. **Paleta ITM em tudo o que é do jogo**: amarelo `#FFD23F`, azul-noite `#0B1040`, laranja `#FF7A1A`. Aparece nas
   barreiras, nas faixas de partida, nas caixas de itens, nas bandeiras, no HUD e nos karts da equipa.
3. **Materiais reais nas personagens**: pele com subsurface, ganga com trama, tecidos com brilho suave, plástico com
   verniz. A forma é cartoon e o material é realista, como nos filmes de animação.
4. **Contornos e leitura**: cores saturadas nas personagens e nos karts, cenário ligeiramente menos saturado, para os
   karts se lerem a 150 km/h.
5. **Pós-processamento comum**: tone mapping ACES, bloom suave, vinheta leve, profundidade de campo só em menus e
   repetições, e motion blur ligado só em "Ultra".

## 4. Condução nova (o centro do jogo)
- Física própria do remake (`ITM_Remake/Scripts/Conducao`), sem o asset do Karting.
- **Drift em 3 níveis** (azul, laranja, roxo) com carga visível nas rodas; o mini-turbo dá 0,6 s, 1,1 s ou 1,8 s.
- **Salto com truque** em qualquer rampa: carregar no salto no ar dá 0,7 s de turbo ao aterrar.
- **Vácuo**: 1,5 s atrás de outro kart enche uma barra de vácuo.
- **Arranque perfeito**: janela de 0,15 s no apagar das luzes.
- **Peso dos pilotos** (leve, médio, pesado) mexe na aceleração, na viragem e nos choques, como antes, mas com efeitos
  visíveis: o kart pesado abana menos e empurra mais.

## 5. Progressão nova: "Volta ao Mundo ITM"
Substitui o modo história antigo.
- **Mapa-mundo animado** com 6 regiões. Cada região tem uma **taça de 4 pistas** e uma **rivalidade**.
- **Carimbos no passaporte** em vez de estrelas: 1 carimbo por acabar, 1 por pódio, 1 por vencer, 1 pelo desafio da
  pista (por exemplo "vence sem levar com itens"). São 4 por pista e 96 ao todo.
- **Rivalidades**: em cada região, um piloto desafia-te em 3 corridas. Se o venceres, desbloqueias esse piloto.
- **Oficina**: os karts melhoram com **peças** ganhas nas corridas (motor, pneus, aerodinâmica), além das moedas. Cada
  kart tem uma árvore com 5 níveis visíveis, do SUCATA ao LENDA.
- **Fama do piloto**: substitui a maestria. Ganha-se a usar o piloto e dá títulos, emotes e a versão dourada.
- Novo modo **Rali ITM**: uma corrida contínua que passa por várias pistas da mesma região, com os últimos eliminados em
  cada posto de controlo.

## 6. Mundo e pistas
| Região | Pistas que ficam (refeitas) | Pistas novas | Referências reais |
|---|---|---|---|
| Porto | Colégio de Gaia, Porto, Porto: Ribeira Abaixo | **Caves de Gaia** (por baixo da terra, entre barris de vinho do Porto) | Ponte Luís I de dois tabuleiros, Cais da Ribeira com barcos rabelo, teleférico de Gaia, funicular dos Guindais |
| Atlântico Norte | Açores: Sete Cidades, Lapónia: Rovaniemi, Base Mecha | **Vulcão do Pico** (subida ao vulcão e descida pela lava fria) | Lagoas Azul e Verde, vacas e hortênsias; aldeia do Pai Natal e auroras |
| Brasil | Rio de Janeiro, Rio: Morro Abaixo, Neo Química Arena | **Escadaria de Santa Teresa** (bondinho e azulejos coloridos) | Bondinho amarelo, escadaria de azulejos, Pão de Açúcar ao fundo |
| Faroeste | Canyon, Canyon: Desfiladeiro, Dino vs Magma | **Comboio do Ouro** (corrida ao lado de um comboio a vapor em fuga) | Desfiladeiros de arenito, pontes de madeira, minas |
| Riviera do Futuro | Mónaco, Mónaco: Corniche, Galactic War | **Neo-Porto 2077** (o Porto do futuro à noite, com néons) | Túnel e porto de Mónaco; ruas do Porto em versão futurista |
| Reino do Espectro | Pizzaria Abandonada, Reino do Espectro, Queda do Espectro | **Biblioteca Assombrada** (livros a voar, escadas que mudam) | Estantes góticas do Porto, sem nomes de lojas reais |

**Regras de pista:**
- Largura de 14 a 18 m.
- 2 atalhos por pista (um com risco, outro com item).
- 1 momento "postal" por volta, um sítio com vista para a paisagem marcante.
- Público e vida animados à volta.
- UV em metros, para os materiais do Poly Haven ficarem à escala certa.

## 7. Pilotos, skins e karts
- **Pilotos:** os 24 e as 9 skins **remodelados por cima dos atuais** em `Ferramentas/personagens_hd.py` (peças `RK_`, materiais `rk_`,
  degradês `grad:`). Cada um é aprovado pelo Augusto antes do seguinte, a começar pelo Paulo.
- **Skins novas:** uma por região para 6 pilotos. Por exemplo, Paulo "Rabelo", Mei Vox "Neon 2077", João o Sujo
  "Mineiro", Paula "Carnaval", Santos "Esquimó", Hélder "Piloto de Mónaco". Mais as 9 skins antigas refeitas.
- **Karts:** os 24 refeitos, mais **6 novos**, um por região: Tuk-Tuk da Ribeira, Moto de Neve, Bondinho Turbo,
  Locomotiva Mini, Moto Neon e Carruagem Fantasma.

## 8. Itens e poderes
Os pesos do sorteio por posição ficam iguais aos do jogo antigo, que estavam equilibrados. Muda o aspeto e a leitura:
- cada item tem um **som, uma silhueta e uma cor únicos**, que se leem a 50 m;
- todos os ataques mostram um aviso no HUD 0,8 s antes de acertarem.

## 9. HUD e menus
- **Estilo "bilhete de viagem":** carimbos, setas de estrada, letras grandes (Lilita One + uma sans condensada).
- **Corrida:** posição grande à esquerda, mini-mapa, item em cima ao centro, barra de poder e de vácuo junto ao
  velocímetro.
- **Menus:** sobre o mapa-mundo animado, com transições em "voo" entre regiões.

## 10. Recursos já no projeto (fase 1)
- 16 materiais URP do Poly Haven: `Assets/Materials/Remake/M_*.mat`.
- 8 modelos com LODs: `Assets/Models/`. Os prefabs são criados em `Assets/Prefabs/Cenario/`.
- 2 céus HDRI (`kloofendal_48d_partly_cloudy`, `noga`).
- Cena de teste: **ITM > Remake > Cena de teste dos recursos**.

## Elenco do remake (decidido a 18/12/2026)
- 30 pilotos base: os 24 atuais + Guna do Porto (deixa de ser skin do Cria) + O Doutor, Prepúcio Lopez, Aurélio Supremo,
  Francisco Moedas e Yumi Hoshino (ids novos 34–38 no gerador; ainda não estão nas listas do jogo).
- Skins: 2 por cada um dos 25 primeiros (50 no total). Já feitas no gerador: Paulo de Gala (39) e Team Espectro Guy (40).
  Falta modelar as outras, incluindo Cria Copa, Guna São João e Guna Inverno. Skins dos 5 novos: a aprovar.
- As versões (prata, ouro, possuído, equipas) aplicam-se sozinhas a todos os pilotos e skins (`ITMVariantes`).
