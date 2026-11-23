# ITM Kart V2 (Unity 6.3) — passo a passo para o Augusto

A V1 (Unity 2022.3) continua intacta no ramo **main**. A V2 está no ramo **v2-unity6**.
Cada ramo é uma "versão paralela" do projeto: mexer num não estraga o outro.

## Abrir a V2 (numa pasta separada, para não misturar com a V1)
1. No GitHub Desktop: **File > Clone repository** → escolhe o `ITM-KART-V0` → em *Local path* põe uma pasta NOVA,
   por exemplo `Documentos\ITM-KART-V2`. (Se usares a linha de comandos:
   `git clone -b v2-unity6 https://github.com/Shiza-ano/ITM-KART-V0.git ITM-KART-V2`.)
2. Ainda no GitHub Desktop, com esse clone aberto: em cima, **Current branch** → escolhe **v2-unity6**.
3. No Unity Hub: **Add > Add project from disk** → escolhe a pasta `ITM-KART-V2` → na coluna *Editor version* escolhe
   **6000.3.29f1** → abre. Se perguntar "Upgrade project?", diz que sim (é esta pasta, a V1 fica noutra).
4. A primeira abertura demora (reimporta tudo). Se aparecer a janela de **Safe Mode**, escolhe *Enter Safe Mode* e
   segue para o passo 6 na mesma.
5. Quando abrir: menu **ITM > V2 > 1. Limpar scripts em falta** (tira os restos do ML-Agents dos karts-bot).
   Depois **ITM > Jogo > 2b** para refazer os mapas.
6. Manda-me o ficheiro `Editor.log`:
   `C:\Users\<o teu nome>\AppData\Local\Unity\Editor\Editor.log` (no Mac: `~/Library/Logs/Unity/Editor.log`).
   É aí que estão todos os erros e avisos — com ele corrijo o que faltar.

## O que testar quando abrir sem erros
- Uma corrida de 3 voltas e uma A-B: os bots seguem a pista, travam nas curvas e não ficam presos nos muros?
- O contorno preto e as cores (pós-processamento) estão iguais à V1?
- Garagem: o kart dourado e os LENDA aparecem bem?

## Pastas
- `V2/notas/migracao.md` — tudo o que mudou e o relatório dos scripts de Editor.
- `V2/notas/video_urp.md` — resumo do vídeo do YouTube e o que aproveitar.
- `V2/videos/` — põe aqui as gameplays (o problema das pistas que prendem o piloto).
- `V2/bugs/` — um ficheiro por problema encontrado na V2.

## Proteger a V1 com uma "tag" (1 minuto, opcional)
Esta sessão não teve permissão para criar a tag no GitHub. Para marcar a V1: no site do GitHub, **Releases > Create a new
release** → *Choose a tag*: escreve `v1-final` → *Target*: **main** → **Publish release**.
