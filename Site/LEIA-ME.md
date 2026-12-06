# Site oficial do ITM Kart

Site estático (HTML, CSS e JS sem bibliotecas), feito para a Netlify. Não usa cookies nem carrega nada de outros sites.

## Publicar na Netlify
1. app.netlify.com > **Add new site > Deploy manually** e arrastar **esta pasta** (ou o zip extraído).
2. Em **Site configuration > Change site name** escolher `itm-kart` (fica `https://itm-kart.netlify.app`).
3. Se o nome ficar diferente, trocar `itm-kart.netlify.app` em: `index.html` (canonical, og:url, og:image, JSON-LD),
   `robots.txt` e `sitemap.xml`.

## O que está em cada ficheiro
- `index.html`: página principal. `js/dados.js`: pilotos, karts, pistas, itens e o link de download (tudo num sítio).
- `js/site.js`: semáforo, filtros, garagem, sorteio dos itens, teclado. `css/site.css`: o aspeto.
- `privacidade.html`, `creditos.html`, `404.html` (a Netlify usa-o sozinha quando uma página não existe).
- `_headers`: cabeçalhos de segurança (CSP, HSTS, etc.) e cache. Por causa da CSP, **não pôr `<script>` nem `style="..."`
  dentro do HTML**: tudo vai para `js/` e `css/`.
- `robots.txt`, `sitemap.xml`, `site.webmanifest`, ícones e `og.jpg` (imagem de quando se partilha o link).

## Nova versão do jogo
Os caminhos são relativos, por isso o site também abre com duplo clique no index.html. Mudar o link nos dois botões de `index.html` (procurar `releases/download`), o tamanho e o SHA-256 em `index.html`
e `js/dados.js`. SHA-256 no PowerShell: `Get-FileHash .\ITM.Kart.zip`.

## Importante
O link do GitHub só funciona para visitantes se o repositório for **público**. Com o repositório privado dá erro 404.
