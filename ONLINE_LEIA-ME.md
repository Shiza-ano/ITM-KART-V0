# ITM Kart · modo ONLINE "Jogar com amigos" (V2.2, ramo `online`)

## O que é
- Corridas só entre amigos, de **2 a 5 jogadores**, sem bots, em qualquer mapa (12 circuitos de 3 voltas e 6 descidas A-B).
- Entra-se em **JOGAR → JOGAR COM AMIGOS (ONLINE)** (botão roxo no ecrã "COMO QUERES JOGAR?").
- Há duas formas de ligar:
  - **PELA INTERNET:** o anfitrião carrega em CRIAR SALA e aparece um **código de 6 letras**. Os amigos escrevem-no e entram, cada um no seu PC e em qualquer sítio (Unity Relay, não é preciso mexer no router).
  - **REDE LOCAL:** todos na mesma rede (Wi-Fi de casa ou da escola), sem contas. O anfitrião vê o IP dele no topo da sala (ex.: `192.168.1.20`) e os amigos escrevem esse IP.

## Regras da sala (o anfitrião escolhe)
| Regra | Opções | Por defeito |
|---|---|---|
| Mapa | os 18 mapas (todos abertos online) | o último usado |
| Regra | TUDO LIBERADO (todos os pilotos, versões e karts no LENDA) · O MEU JOGO (só o que tens na conta, com os teus níveis e melhorias) | TUDO LIBERADO |
| Velocidade igual | SIM: todos a 132 km/h nas descidas e 112 km/h nos circuitos, com aceleração 12,4, manobra 4,3 e força 1,5 (o kart só muda o aspeto). NÃO: cada kart com as suas stats | SIM |
| Itens | caixas de itens ligadas ou desligadas | SIM |
| Poderes | poderes das personagens nas descidas A-B | SIM |
| Voltas | 1 a 5, nos circuitos | 3 |

## Regras justas que o jogo aplica sozinho
- **Arranque:** a partida é marcada pelo relógio do anfitrião, à mesma hora para todos. As luzes têm o mesmo ritmo em todos os PCs e o arranque perfeito vale +7.
- **Grelha:** na 1.ª corrida é sorteada. Depois é pela ordem inversa da corrida anterior: quem ganhou parte em último, como no Mario Kart.
- **Ajudas desligadas:** sem condução assistida, sem elástico, sem evento da semana e sem saltar os cartões com ENTER.
- **Fim da corrida:** acaba quando todos cortam a meta ou 30 s depois do 1.º. Quem não acabou fica atrás de quem acabou, ordenado pela distância que fez.
- **Pontos da sala:** 10 / 8 / 6 / 4 / 2 pontos pela ordem de chegada e 1 ponto para quem não acabou. Os pontos e as vitórias somam enquanto jogam juntos.
- **Moedas:** 300 / 200 / 150 / 100 moedas, só no modo O MEU JOGO e só com pelo menos 2 jogadores a acabar. No TUDO LIBERADO não se ganha nada, para não se fazer moedas fácil.
- **Votação no fim:** REVANCHE ou VOLTAR À SALA, durante 20 s. Em empate há revanche.

## Coisas extra que foram feitas (sem terem sido pedidas)
- Rede local sem contas. Também serve para testar sozinho, com o jogo aberto 2 vezes no mesmo PC (ver mais abaixo).
- O anfitrião confirma que todos usam o mesmo .exe. Com uma versão diferente, o amigo é avisado e não entra.
- Frases rápidas em vez de chat livre (BORA!, GG!, AHAHAH, DESCULPA!...). Na corrida usam-se as teclas **1 a 4**.
- O anfitrião pode tirar alguém da sala (botão X na carta) e há um botão COPIAR para o código.
- Ping de cada jogador na sala e na corrida.
- Na corrida aparece o nome dos amigos por cima dos karts, com a posição (ex.: "2.º JOÃO") e "META" quando acabam.
- Os amigos veem as faíscas do teu drift, com a cor do nível do mini-turbo, e a chama do turbo.
- Os itens e os poderes de cada um aparecem em todos os PCs. Quem é atingido decide no PC dele e avisa os outros.
- Choques entre karts com empurrão para os dois lados.
- Quando um kart parte, os outros também o veem partir.
- Mensagem "ACERTASTE NO JOÃO!" quando acertas num amigo.
- Destaques no fim: MELHOR VOLTA, MAIS CERTEIRO e SACO DE PANCADA.
- Se alguém sair a meio, o kart dele desaparece e a corrida continua. Se for o anfitrião a sair, a sala fecha e todos voltam ao menu com o motivo.
- O ESC abre um menu sem pausar o jogo (porque os outros continuam a correr), com a opção SAIR DA SALA.
- O jogo continua a correr com a janela em segundo plano (Alt+Tab).
- **Missão online:** acabar 3 corridas com amigos dá o título **PILOTO ONLINE** e 1500 moedas. Ganhar uma corrida contra 2 ou mais amigos dá o título **REI DA SALA**. Os títulos equipam-se no PERFIL.

## Como fazer a build com o online
1. No GitHub Desktop (ou `git checkout online`), muda para o ramo **`online`**.
2. Abre o projeto no Unity 6.3. Na 1.ª vez o Unity descarrega 2 pacotes novos, o que precisa de internet e demora alguns minutos:
   - **Netcode for GameObjects 2.11.2**
   - **Multiplayer Services 2.5.0**

   Os pacotes estão no `Packages/manifest.json`.
3. Espera que a Consola não tenha erros vermelhos. Se aparecer o aviso "Enter Safe Mode?", escolhe **Ignore** e manda-me a mensagem de erro.
4. **Só para jogar pela internet** (a rede local funciona sem isto):
   1. Abre **Edit → Project Settings → Services** e liga o projeto a uma organização e a um projeto teus. Se o projeto já ligado ("kartt") não for teu, escolhe "Unlink" e cria um novo.
   2. Abre o dashboard (cloud.unity.com) desse projeto e ativa a **Relay** e a **Lobby** em Multiplayer. O plano grátis chega para salas de 5.
5. **File → Build Profiles → Windows → Build**, tal como antes. Só mudaram scripts e não houve shaders novos, por isso a build deve demorar mais ou menos o mesmo que a última.
6. Não precisas de correr o ITM > Jogo > 2b nem as fotos dos mapas.

## Como jogar
- **Rede local:**
  - O anfitrião abre o jogo e faz JOGAR → JOGAR COM AMIGOS → REDE LOCAL → CRIAR SALA. Na 1.ª vez, o Windows pergunta pela firewall: carrega em **Permitir** (porta 7788).
  - Os amigos escrevem o IP que aparece no topo da sala e carregam em ENTRAR.
- **Internet:** o anfitrião faz PELA INTERNET → CRIAR SALA e diz o código aos amigos, que o escrevem e carregam em ENTRAR.
- **Na sala:** cada um escolhe o piloto, a versão e o kart e carrega em **FICAR PRONTO**. O anfitrião escolhe o mapa e as regras e carrega em **COMEÇAR** quando estiverem todos prontos.
- **Testar sozinho:** abre o .exe 2 vezes. Numa janela faz REDE LOCAL → CRIAR SALA; na outra escreve o IP `127.0.0.1` e carrega em ENTRAR. Para ver as duas janelas, carrega em **Alt+Enter** para passar o jogo a janela.

## Rede da escola (V2.2b: MODO ESCOLA)
- Muitas escolas bloqueiam o UDP, que é o que o Relay da Unity usa por omissão (DTLS). No ecrã JOGAR COM AMIGOS há o botão
  **LIGAÇÃO: NORMAL / MODO ESCOLA (WebSocket)**: no modo escola a ligação ao Relay vai por WebSocket seguro (WSS, sobre TCP).
- Não é preciso lembrar-se: se a ligação normal falhar (a criar a sala, ou a entrar e sem resposta do anfitrião em 15 s),
  o jogo tenta sozinho pelo modo escola e, se der, deixa-o ligado nesse PC.
- Cada PC escolhe o seu: o anfitrião pode estar em casa no normal e os amigos na escola no modo escola.
- Se nem assim der, a escola bloqueia também o WebSocket do Relay: usem a REDE LOCAL (todos no mesmo Wi-Fi) ou o hotspot de um telemóvel.

## Correções V2.2b (depois do 1.º teste a 5)
- Os karts online ficavam com o kart original do Karting: faltava a carenagem ITM antes do kart da garagem (agora é igual ao jogo normal).
- O motor do Karting tocava nos karts dos amigos: calado.
- Sem som online (efeitos e vozes): o volume geral ficava a zero se um frame saltasse a janela de 0,1 s em que era reposto. Agora é reposto sempre, e há uma verificação aos 4 s.
- Textos sobrepostos: título/subtítulo da sala e as cartas, valores das regras por baixo das setas, dica das teclas 1 a 4 em cima da ajuda, aviso da missão em cima de RESULTADOS.
- Com VELOCIDADE IGUAL: NÃO, o cartão do início mostra a velocidade de ponta do teu kart (ex.: Kart do Colégio LENDA 121 km/h contra Kart ITM Coroa LENDA 143 km/h nos A-B).

## Ficheiros
- `Assets/ITM_Jogo/Scripts/Online/`:
  - `ITMOnline` (sala e mensagens)
  - `ITMOnlineRede` (Netcode)
  - `ITMOnlineServicos` (código pela internet)
  - `ITMOnlineCorrida` (corrida)
  - `ITMRemoto` (kart de um amigo)
  - `ITMOnlineFim` (resultados e votação)
  - `ITMOnlineUI` (ecrãs)
  - `ITMOnlineDados` (dados, missão e grelha)
- Mudanças pequenas em `ITMKartsNaCorrida`, `ITMPista`, `ITMItens`, `ITMConducao`, `ITMIntroCorrida`, `ITMPausa`, `ITMDano`, `ITMPoderes`, `ITMPilotos`, `ITMVozes`, `ITMJornada` (condução assistida), `ITMGaragemTeste` e `ITMHistoriaUI`. Todas só atuam quando `ITMOnline.EmCorrida` é verdadeiro, por isso o jogo normal fica igual.
- `Ferramentas/compilacao/NetcodeStub.cs`: stubs para verificar a compilação sem o Unity.
