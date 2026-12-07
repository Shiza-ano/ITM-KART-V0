/* ITM Kart: dados do jogo usados pelo site (tirados do código da versão 2.2). */
window.ITM = {
  download: {
    url: "https://github.com/Shiza-ano/ITM-KART-V0/releases/download/V2.2/ITM.Kart.zip",
    versao: "2.2",
    data: "7 de dezembro de 2026",
    bytes: 484676069,
    descomprimido: 1710234411,
    sha256: "c51db52e99deee12890d48db178f91c26a5ca787a3b1cc6b9f9e422633d48725"
  },

  raridades: {
    "Comum": "#9aa3ad", "Raro": "#3cb44b", "Super Raro": "#2f6bea", "Épico": "#9b4dff",
    "Mítico": "#e63946", "Lendário": "#ffb000", "Celestial": "#7fe7ff"
  },

  // id da carta, nome, raridade, poder, o que faz, skins [id, nome]
  pilotos: [
    [0, "Paulo", "Comum", "Camisa do Baiano", "Escudo durante 6 s.", [[2, "Mecha Paulo"]]],
    [10, "Mourão", "Comum", "Pastel de Nata", "Lança uma nata para a frente."],
    [11, "Jhonny B.", "Comum", "Óleo de Barba", "Deixa uma mancha de óleo atrás de si."],
    [15, "MJC", "Comum", "Cartão Vermelho", "Bomba à frente que rebenta numa área de 6 m."],
    [16, "Francesinha", "Raro", "Tornado Picante", "Tornado de 60 m pela estrada que faz rodar o primeiro kart que apanhar."],
    [18, "Vicente", "Raro", "Cabeçada", "Remata uma bola para a frente."],
    [29, "Paula", "Raro", "Caracóis", "Bolha de 6 s que protege e puxa as moedas."],
    [12, "Santos", "Super Raro", "Zero Medo das Curvas", "3 turbos curtos seguidos.", [[19, "Santos Gym"]]],
    [20, "Hélder", "Super Raro", "Descida de Ski", "3 turbos, cada um com escudo."],
    [22, "Cria do Rio", "Super Raro", "Chinelo Voador", "Atira 3 chinelos seguidos.", [[23, "Guna do Porto"]]],
    [28, "Coxinha", "Super Raro", "Crocância", "Coxinha gigante a rolar 5 s que empurra os karts para os lados."],
    [8, "Team Dino Guy", "Épico", "Bolas da Team Dino", "2 bolas de picos teleguiadas.", [[9, "Team Magma Guy"]]],
    [14, ".PNG Guy", "Épico", "Fundo Transparente", "Fica intangível 5 s: atravessa karts e nada lhe acerta."],
    [27, "Gavião", "Épico", "Voo Rasante", "Mergulha para a frente do kart da frente e fá-lo rodar."],
    [1, "Kuma", "Mítico", "Ippon", "Agarra o kart da frente e atira-o por cima para trás."],
    [13, "Magma", "Mítico", "Rasto de Lava", "Turbo forte que deixa lava atrás."],
    [30, "Mei Vox", "Mítico", "Nota Alta", "Onda de som que faz rodar quem estiver a 10 m.", [[32, "Mei Sakura"]]],
    [31, "Rui Turbo", "Mítico", "Pit Stop Perfeito", "Turbo longo de 3 s com escudo.", [[33, "Rui Retro"]]],
    [3, "Paulo Animatronic", "Lendário", "Susto da Meia-Noite", "Rebenta à volta e faz rodar quem estiver a 12 m.", [[4, "Paulo Golden"]]],
    [5, "Dino", "Lendário", "Ovos em Órbita", "3 ovos a girar à volta e mais 10 % de velocidade.", [[6, "Mecha Dino"]]],
    [17, "João o Sujo", "Lendário", "Nuvem de Moscas", "Trovoada por cima de si durante 8 s.", [[24, "João o Limpo"]]],
    [25, "Mentelisa", "Lendário", "Hipnose", "Os 3 da frente andam aos ziguezagues durante 4 s."],
    [26, "Dragão Azul", "Lendário", "Sopro Azul", "Voa por cima da pista 6 s, imune a tudo."],
    [21, "Espectro", "Celestial", "Tempo Parado", "Os outros ficam em câmara lenta e ele entra em modo lenda."]
  ],

  // pasta, nome, como se ganha
  versoes: [
    ["normal", "Normal", "A versão com que a personagem chega."],
    ["prata", "Prateada", "Compra-se com moedas."],
    ["ouro", "Dourada", "Ganha-se no nível 5 de maestria da personagem, com aura."],
    ["possuido", "Possuída", "Versão das equipas: tomada pelo Espectro."],
    ["dino", "Equipa Dino", "Versão das equipas: as cores do Dino."],
    ["magma", "Equipa Magma", "Versão das equipas: as cores do Magma."]
  ],

  // 4 karts por bioma; o nível 5 é o LENDA
  biomas: [
    { id: "porto", nome: "Porto", cor: "#2f6bea", raridade: "Comum",
      texto: "Casa. É daqui que a malta do ITM parte para a volta ao mundo.",
      karts: [["colegio", "Kart do Colégio"], ["rabelo", "Barco Rabelo"], ["eletrico", "Elétrico 67"], ["trono", "Trono"]] },
    { id: "atlantico", nome: "Atlântico Norte", cor: "#2fa8a0", raridade: "Raro",
      texto: "A base Mecha está escondida no vulcão dos Açores. Daqui foge-se para o gelo da Lapónia.",
      karts: [["chuveiro", "Chuveiro"], ["treno", "Trenó a Jato"], ["vulcao", "Kart Vulcão"], ["tanque", "Tanque"]] },
    { id: "brasil", nome: "Brasil", cor: "#2f9e4a", raridade: "Super Raro",
      texto: "Do morro ao estádio: o Rio de Janeiro não perdoa curvas mal feitas.",
      karts: [["banana", "Banana"], ["pizza", "Pizza"], ["fusca", "Fusca de Carnaval"], ["kombi", "Kombi da Praia"]] },
    { id: "faroeste", nome: "Faroeste", cor: "#e8742a", raridade: "Épico",
      texto: "O deserto onde o Dino e o Magma lutam há milhões de anos.",
      karts: [["taco", "Taco"], ["broca", "Broca"], ["diligencia", "Diligência do Xerife"], ["trex", "Esqueleto T-Rex"]] },
    { id: "riviera", nome: "Riviera do Futuro", cor: "#ff4fa0", raridade: "Mítico",
      texto: "Mónaco à noite, cheio de néons. É daqui que se parte para o espaço.",
      karts: [["jdm", "JDM 09"], ["formula", "Fórmula Riviera"], ["nave", "Nave Hover"], ["ninja", "Ninja"]] },
    { id: "espectro", nome: "Reino do Espectro", cor: "#b040ff", raridade: "Lendário",
      texto: "O fim da volta ao mundo. Ninguém vê o Espectro passar.",
      karts: [["dragao", "Dragão"], ["abobora", "Abóbora Assombrada"], ["pesadelo", "Pesadelo"], ["coroa", "Kart ITM Coroa"]] }
  ],

  // ficheiro, nome, tipo
  mapas: [
    ["colgaia", "Colégio de Gaia", "voltas"], ["porto", "Porto", "voltas"], ["porto_ab", "Porto: Ribeira Abaixo", "ab"],
    ["favela", "Rio de Janeiro", "voltas"], ["rio_ab", "Rio: Morro Abaixo", "ab"], ["arena", "Neo Química Arena", "voltas"],
    ["montes_verdes", "Açores: Sete Cidades", "ab"], ["natal", "Lapónia: Rovaniemi", "voltas"], ["mecha", "Base Mecha", "voltas"],
    ["canyon", "Canyon", "voltas"], ["canyon_ab", "Canyon: Desfiladeiro", "ab"], ["batalha", "Dino vs Magma", "voltas"],
    ["monaco", "Mónaco", "voltas"], ["monaco_ab", "Mónaco: Corniche", "ab"], ["galactico", "Galactic War", "voltas"],
    ["pizzaria", "Pizzaria Abandonada", "voltas"], ["espectro", "Reino do Espectro", "voltas"], ["espectro_ab", "Queda do Espectro", "ab"]
  ],

  // sorteio das caixas: pesos reais do ITMItens.cs, por posição na corrida
  itens: {
    turbo: ["Turbo", "Acelera durante 2,2 s."],
    escudo: ["Escudo", "Bolha que te protege durante 9 s."],
    oleo: ["Óleo", "Mancha atrás de ti: quem passa por cima roda."],
    nata: ["Pastel de Nata", "Lançado para a frente."],
    triplo: ["Triplo Turbo", "3 turbos de 1,6 s, um de cada vez."],
    bola: ["Bola", "Remate para a frente."],
    muro: ["Muro", "Levanta um muro 4 m atrás de ti."],
    fumo: ["Fumo", "Cortina de fumo 5 m atrás de ti."],
    picos: ["Bola de Picos", "Vai direita ao 1.º lugar."],
    lenda: ["Modo Lenda", "7 s a fundo, sem nada que te pare."],
    trovoada: ["Trovoada", "Um raio em cada um dos outros karts."]
  },
  sorteio: {
    frente: { nome: "Na frente", nota: "no primeiro quarto do pelotão",
      p: [["oleo", 20], ["bola", 20], ["muro", 15], ["escudo", 15], ["fumo", 15], ["turbo", 8]] },
    meio: { nome: "No meio", nota: "entre os 25 % e os 60 % do pelotão",
      p: [["bola", 17], ["nata", 15], ["turbo", 12], ["triplo", 11], ["picos", 10], ["oleo", 10], ["fumo", 9], ["muro", 8], ["escudo", 8]] },
    tras: { nome: "Lá atrás", nota: "nos últimos 40 % do pelotão",
      p: [["triplo", 20], ["lenda", 14], ["picos", 13], ["nata", 13], ["turbo", 12], ["trovoada", 12], ["bola", 10], ["escudo", 6]] }
  }
};
