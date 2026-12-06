/* ITM Kart: interações do site. Sem cookies, sem pedidos a outros sites. */
(function () {
  "use strict";
  var D = window.ITM;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var el = function (tag, attrs, html) {
    var e = document.createElement(tag);
    if (attrs) Object.keys(attrs).forEach(function (k) { e.setAttribute(k, attrs[k]); });
    if (html != null) e.innerHTML = html;
    return e;
  };
  var pad = function (n) { return (n < 10 ? "0" : "") + n; };
  var reduzir = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------------------------------------------------------- semáforo da abertura */
  (function () {
    var s = $("#semaforo"), bt = $("#bt-abertura");
    if (!s) return;
    var luzes = s.querySelectorAll("span");
    if (reduzir) return;
    var i = 0;
    var t = setInterval(function () {
      if (i < luzes.length) { luzes[i].classList.add("acesa"); i++; return; }
      clearInterval(t);
      setTimeout(function () {
        luzes.forEach(function (l) { l.classList.remove("acesa"); });
        s.classList.add("partida");
        bt.classList.add("pronto");
        setTimeout(function () { s.classList.remove("partida"); s.classList.add("apagado"); }, 1400);
      }, 450 + Math.random() * 400);
    }, 420);
  })();

  /* ---------------------------------------------------------- menu em ecrãs pequenos */
  var mbt = $(".menu-bt"), menu = $("#menu");
  mbt.addEventListener("click", function () {
    var abre = !menu.classList.contains("aberto");
    menu.classList.toggle("aberto", abre);
    mbt.setAttribute("aria-expanded", abre);
  });
  menu.addEventListener("click", function (e) {
    if (e.target.tagName === "A") { menu.classList.remove("aberto"); mbt.setAttribute("aria-expanded", "false"); }
  });

  /* ---------------------------------------------------------- rota do modo história */
  var rota = $("#rota");
  D.biomas.forEach(function (b) {
    var li = el("li", null, '<img src="/img/biomas/' + b.id + '.webp" alt="" loading="lazy" width="270" height="480"><span>' + b.nome + "</span>");
    li.style.setProperty("--cor", b.cor);
    rota.appendChild(li);
  });

  /* ---------------------------------------------------------- botões segmentados */
  function segmentado(alvo, opcoes, inicial, aoMudar) {
    opcoes.forEach(function (o) {
      var b = el("button", { type: "button", "aria-pressed": o[0] === inicial ? "true" : "false", "data-v": o[0] }, o[1]);
      if (o[2]) { var bola = el("span", { class: "bola", "aria-hidden": "true" }); bola.style.setProperty("--cor", o[2]); b.prepend(bola); }
      b.addEventListener("click", function () {
        alvo.querySelectorAll("button").forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
        aoMudar(o[0]);
      });
      alvo.appendChild(b);
    });
  }

  /* ---------------------------------------------------------- pilotos */
  // versões de equipa que não existem no jogo (ITMMaestria.cs): Dino e Mecha Dino, Magma e Espectro não têm equipa;
  // o Team Dino Guy só tem a da equipa rival (e o Team Magma Guy também)
  function existe(id, v) {
    if ((id === 5 || id === 6 || id === 13 || id === 21) && (v === "dino" || v === "magma")) return false;
    if ((id === 8 && v === "dino") || (id === 9 && v === "magma")) return false;
    return true;
  }
  var nomeVersao = {}; D.versoes.forEach(function (v) { nomeVersao[v[0]] = v; });
  var estado = { versao: "normal", rar: "todas" };
  var grelha = $("#cartas");

  D.pilotos.forEach(function (p) {
    var b = el("button", { type: "button", class: "carta", "data-id": p[0], "data-rar": p[2] });
    b.innerHTML = '<img src="/img/pilotos/normal/' + pad(p[0]) + '.webp" alt="" loading="lazy" width="300" height="366">' +
      '<span class="sr">' + p[1] + ", " + p[2] + ". </span><span class=\"poder\">" + p[3] + "</span>";
    b.addEventListener("click", function () { abrirFicha(p); });
    grelha.appendChild(b);
  });

  function filtrarPilotos() {
    var n = 0;
    grelha.querySelectorAll(".carta").forEach(function (c) {
      var id = +c.dataset.id;
      var ok = (estado.rar === "todas" || c.dataset.rar === estado.rar) && existe(id, estado.versao);
      c.hidden = !ok;
      if (ok) { n++; c.querySelector("img").src = "/img/pilotos/" + estado.versao + "/" + pad(id) + ".webp"; }
    });
    $("#n-pilotos").textContent = n === 1 ? "1 piloto" : n + " pilotos";
    $("#sem-pilotos").hidden = n > 0;
  }
  segmentado($("#f-versao"), D.versoes.map(function (v) { return [v[0], v[1]]; }), "normal", function (v) { estado.versao = v; filtrarPilotos(); });
  segmentado($("#f-rar"), [["todas", "Todas"]].concat(Object.keys(D.raridades).map(function (r) { return [r, r, D.raridades[r]]; })), "todas",
    function (v) { estado.rar = v; filtrarPilotos(); });
  filtrarPilotos();

  var dlg = $("#ficha");
  function abrirFicha(p) {
    var cor = D.raridades[p[2]];
    $("#fp-nome").textContent = p[1];
    var rar = $("#fp-rar"); rar.textContent = p[2]; rar.style.setProperty("--cor", cor);
    $("#fp-poder").textContent = "Poder: " + p[3];
    $("#fp-desc").textContent = p[4];
    var img = $("#fp-img");
    function mostrar(id, v, nome) {
      img.src = "/img/pilotos/" + v + "/" + pad(id) + ".webp";
      img.alt = "Carta de " + nome + ", versão " + nomeVersao[v][1].toLowerCase();
      $("#fp-nota").textContent = nomeVersao[v][1] + ": " + nomeVersao[v][2];
    }
    var lv = $("#fp-versoes"); lv.innerHTML = "";
    D.versoes.forEach(function (v) {
      if (!existe(p[0], v[0])) return;
      var b = el("button", { type: "button", "aria-pressed": v[0] === estado.versao ? "true" : "false", "aria-label": "Versão " + v[1] },
        '<img src="/img/pilotos/' + v[0] + "/" + pad(p[0]) + '.webp" alt="" width="300" height="366">');
      b.addEventListener("click", function () {
        lv.querySelectorAll("button").forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
        $("#fp-skins").querySelectorAll("button").forEach(function (x) { x.setAttribute("aria-pressed", "false"); });
        mostrar(p[0], v[0], p[1]);
      });
      lv.appendChild(b);
    });
    var v0 = existe(p[0], estado.versao) ? estado.versao : "normal";
    mostrar(p[0], v0, p[1]);
    var ls = $("#fp-skins"); ls.innerHTML = "";
    var skins = p[5] || [];
    $("#fp-skins-bloco").hidden = skins.length === 0;
    skins.forEach(function (s) {
      var b = el("button", { type: "button", "aria-pressed": "false", "aria-label": "Skin " + s[1] },
        '<img src="/img/pilotos/normal/' + pad(s[0]) + '.webp" alt="" width="300" height="366">');
      b.addEventListener("click", function () {
        ls.querySelectorAll("button").forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
        lv.querySelectorAll("button").forEach(function (x) { x.setAttribute("aria-pressed", "false"); });
        img.src = "/img/pilotos/normal/" + pad(s[0]) + ".webp";
        img.alt = "Carta da skin " + s[1];
        $("#fp-nota").textContent = s[1] + ": skin de " + p[1] + ", compra-se com joias.";
      });
      ls.appendChild(b);
    });
    if (typeof dlg.showModal === "function") dlg.showModal(); else dlg.setAttribute("open", "");
  }
  $("#fp-fechar").addEventListener("click", function () { dlg.close(); });
  dlg.addEventListener("click", function (e) { if (e.target === dlg) dlg.close(); });

  /* ---------------------------------------------------------- garagem */
  var g = { bioma: 0, kart: 0, nivel: 1 };
  var lista = $("#biomas"), palco = $("#palco"), kimg = $("#k-img"), slider = $("#k-nivel");
  D.biomas.forEach(function (b, i) {
    var li = el("li", { role: "presentation" });
    var bt = el("button", { type: "button", role: "tab", id: "tab-" + b.id, "aria-controls": "palco", "aria-selected": i === 0 ? "true" : "false",
      tabindex: i === 0 ? "0" : "-1" }, '<img src="/img/biomas/' + b.id + '.webp" alt="" loading="lazy" width="270" height="480"><span>' + b.nome +
      "<small>" + b.raridade + "</small></span>");
    bt.style.setProperty("--cor", b.cor);
    bt.addEventListener("click", function () { escolherBioma(i, true); });
    bt.addEventListener("keydown", function (e) {
      var d = e.key === "ArrowDown" || e.key === "ArrowRight" ? 1 : e.key === "ArrowUp" || e.key === "ArrowLeft" ? -1 : 0;
      if (!d) return;
      e.preventDefault();
      var n = (i + d + D.biomas.length) % D.biomas.length;
      escolherBioma(n, true);
      $("#tab-" + D.biomas[n].id).focus();
    });
    li.appendChild(bt); lista.appendChild(li);
  });

  function mostrarKart(anima) {
    var b = D.biomas[g.bioma], k = b.karts[g.kart];
    var lenda = g.nivel === 5;
    $("#k-nome").textContent = k[1];
    kimg.src = "/img/karts/" + k[0] + "_" + g.nivel + ".webp";
    kimg.alt = k[1] + (lenda ? ", nível LENDA" : ", nível " + g.nivel);
    $("#k-selo").hidden = !lenda;
    $("#k-nivel-txt").textContent = lenda ? "LENDA" : "Nível " + g.nivel;
    slider.setAttribute("aria-valuetext", lenda ? "Nível 5, LENDA" : "Nível " + g.nivel);
    if (anima && !reduzir) { kimg.classList.remove("troca"); void kimg.offsetWidth; kimg.classList.add("troca"); }
    $("#karts-bioma").querySelectorAll("button").forEach(function (x, j) { x.setAttribute("aria-pressed", j === g.kart ? "true" : "false"); });
  }
  function escolherBioma(i, anima) {
    g.bioma = i; g.kart = 0;
    var b = D.biomas[i];
    lista.querySelectorAll("[role=tab]").forEach(function (t, j) {
      t.setAttribute("aria-selected", j === i ? "true" : "false"); t.setAttribute("tabindex", j === i ? "0" : "-1");
    });
    palco.setAttribute("aria-labelledby", "tab-" + b.id);
    palco.style.setProperty("--cor", b.cor);
    $("#k-bioma").textContent = b.texto;
    $("#k-rar").textContent = "Karts " + ({ "Comum": "comuns", "Raro": "raros", "Super Raro": "super raros", "Épico": "épicos", "Mítico": "míticos", "Lendário": "lendários" })[b.raridade];
    var kb = $("#karts-bioma"); kb.innerHTML = "";
    b.karts.forEach(function (k, j) {
      var bt = el("button", { type: "button", "aria-pressed": j === 0 ? "true" : "false" },
        '<img src="/img/karts/' + k[0] + '_5.webp" alt="" loading="lazy">' + k[1]);
      bt.addEventListener("click", function () { g.kart = j; mostrarKart(true); });
      kb.appendChild(bt);
    });
    mostrarKart(anima);
  }
  slider.addEventListener("input", function () { g.nivel = +slider.value; mostrarKart(true); });
  escolherBioma(0, false);
  // pré-carrega os 5 níveis do kart visível para a barra não piscar
  slider.addEventListener("pointerdown", function () {
    var k = D.biomas[g.bioma].karts[g.kart][0];
    for (var n = 1; n <= 5; n++) { var im = new Image(); im.src = "/img/karts/" + k + "_" + n + ".webp"; }
  });

  /* ---------------------------------------------------------- caixas de itens */
  var barras = $("#barras");
  function mostrarSorteio(pos) {
    var s = D.sorteio[pos], total = s.p.reduce(function (a, x) { return a + x[1]; }, 0);
    $("#posicao-nota").textContent = s.nome + " quer dizer " + s.nota + ".";
    barras.innerHTML = "";
    s.p.forEach(function (x) {
      var it = D.itens[x[0]], pct = (Math.round(x[1] / total * 1000) / 10).toString().replace(".", ",");
      var li = el("li", null, '<img src="/img/itens/' + x[0] + '.webp" alt="" width="112" height="112" loading="lazy">' +
        '<div class="nome">' + it[0] + "<small>" + it[1] + '</small><div class="trilho"><i></i></div></div><span class="pct">' + pct + " %</span>");
      li.querySelector("i").style.setProperty("--p", (x[1] / s.p[0][1] * 100) + "%");
      barras.appendChild(li);
    });
  }
  segmentado($("#f-posicao"), Object.keys(D.sorteio).map(function (k) { return [k, D.sorteio[k].nome]; }), "frente", mostrarSorteio);
  mostrarSorteio("frente");

  /* ---------------------------------------------------------- pistas */
  var lp = $("#lista-pistas");
  D.mapas.forEach(function (m) {
    var ab = m[2] === "ab";
    var f = el("figure", { class: "pista", "data-tipo": m[2] },
      '<div class="foto"><img src="/img/mapas/' + m[0] + '.webp" alt="Vista da pista ' + m[1] + '" loading="lazy" width="760" height="380">' +
      '<span class="tipo' + (ab ? " ab" : "") + '">' + (ab ? "A para B" : "3 voltas") + "</span></div><figcaption>" + m[1] + "</figcaption>");
    lp.appendChild(f);
  });
  function filtrarPistas(t) {
    var n = 0;
    lp.querySelectorAll(".pista").forEach(function (p) { var ok = t === "todas" || p.dataset.tipo === t; p.hidden = !ok; if (ok) n++; });
    $("#n-pistas").textContent = n + " pistas";
  }
  var nv = D.mapas.filter(function (m) { return m[2] === "voltas"; }).length;
  segmentado($("#f-pistas"), [["todas", "Todas (" + D.mapas.length + ")"], ["voltas", "3 voltas (" + nv + ")"], ["ab", "A para B (" + (D.mapas.length - nv) + ")"]],
    "todas", filtrarPistas);
  filtrarPistas("todas");

  /* ---------------------------------------------------------- teclado */
  var acoes = $("#acoes");
  function realcar(a) {
    document.querySelectorAll("#teclado .tecla").forEach(function (t) { t.classList.toggle("ativa", t.dataset.a === a); });
    acoes.querySelectorAll("li").forEach(function (l) { l.classList.toggle("ativa", l.dataset.a === a); });
  }
  document.querySelectorAll("#teclado .tecla[data-a]").forEach(function (t) {
    t.addEventListener("mouseenter", function () { realcar(t.dataset.a); });
    t.addEventListener("click", function () { realcar(t.dataset.a); });
  });
  acoes.querySelectorAll("li").forEach(function (l) { l.addEventListener("mouseenter", function () { realcar(l.dataset.a); }); });
  $("#teclado").addEventListener("mouseleave", function () { realcar(null); });

  /* ---------------------------------------------------------- copiar SHA-256 */
  var cb = $("#copiar-sha");
  cb.addEventListener("click", function () {
    var txt = $("#sha").textContent.trim();
    var ok = function () { cb.textContent = "Copiado"; setTimeout(function () { cb.textContent = "Copiar SHA-256"; }, 1800); };
    if (navigator.clipboard) navigator.clipboard.writeText(txt).then(ok, function () {});
  });
})();
