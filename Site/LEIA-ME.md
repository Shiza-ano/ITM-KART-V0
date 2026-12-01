# Site do ITM Kart

Página do jogo para os colegas descarregarem o .zip depois da entrega. Uma página só (`index.html`), sem servidor.

## Pôr o download
Abrir `index.html` e mudar o bloco **CONFIGURAÇÃO** (no fim do ficheiro):
```js
const LINK_DOWNLOAD = "https://github.com/Shiza-ano/ITM-KART-V0/releases/download/v1.0/ITMKart.zip";
const TAMANHO = "650 MB";
const EQUIPA = "Augusto · ... · ... · ...";
```
Enquanto `LINK_DOWNLOAD` estiver vazio, o botão diz **EM BREVE**.

## Onde pôr o .zip
- **GitHub Releases** (recomendado): no repositório, *Releases > Draft a new release*, arrastar o `ITMKart.zip`
  (até 2 GB) e copiar o link do ficheiro.
- Ou Google Drive / OneDrive com link público de download.

## Publicar o site (GitHub Pages, grátis)
1. Criar um repositório novo (ex.: `itm-kart-site`) e copiar para lá o conteúdo desta pasta `Site`.
2. *Settings > Pages > Branch: main / root > Save*. Fica em `https://<utilizador>.github.io/itm-kart-site/`.

## Notas
- `noindex`: o site não aparece no Google (há colegas e professores reais como personagens); partilhem o link.
- As imagens vêm do jogo (cartas, fotos dos mapas, arte dos biomas). Para atualizar, substituir os ficheiros em `img/`.
