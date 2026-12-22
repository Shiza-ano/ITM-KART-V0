using System.Collections.Generic;
using KartGame.KartSystems;
using UnityEngine;

namespace ITMJogo
{
    // Power-ups (como no Mario Kart / SuperTuxKart): a caixa "?" dá um item, que fica guardado
    // até ser usado (ESPAÇO para o jogador; os bots usam sozinhos).
    //  TURBO · TRIPLO TURBO (3 cargas) · ESCUDO · ÓLEO (mancha que faz piões) · NATA (pastel de nata
    //  teleguiado ao kart da frente) · BOLA (remate a direito que ressalta nas paredes) · MURO (tijolos
    //  largados atrás) · FUMO (nuvem que tapa a vista e trava) · PICOS (bola de picos voadora que vai
    //  atrás do 1.º lugar) · TROVOADA (atinge todos os outros) · MODO LENDA (invencível e rápido)
    //  · SUPER SACO (+5 moedas)
    public class ITMItens : MonoBehaviour
    {
        public enum Item { Nada, Turbo, Escudo, Oleo, Nata, Moedas, TriploTurbo, Bola, Muro, Lenda, Trovoada, Fumo, Picos, SuperSaco,
                           // v0.9o: mecânicas dos poderes dos pilotos (ITMPoderesFX)
                           Onda, Intangivel, BolhaIma, Bomba, Tornado, BolaRolante, Orbita, Laser, Lava, Hipnose, Nuvem, TempoParado, Voo, Mergulho,
                           Ippon,   // V2.1p: IPPON do Kuma (no fim, para não mudar os números dos outros)
                           // REMAKE: um poder só de cada base (ITMPoderesRK)
                           Refletir, Fornada, Troca, Falta, Compra, Ricochete, Martelada, Grito, PitStop, ZonaTonta, Abanao, Aura, MoedasFalsas, Apagar }

        public static string Nome(Item i)
        {
            switch (i)
            {
                case Item.Turbo: return "TURBO";
                case Item.Escudo: return "ESCUDO";
                case Item.Oleo: return "ÓLEO";
                case Item.Nata: return "PASTEL DE NATA";
                case Item.Moedas: return "MOEDAS";
                case Item.TriploTurbo: return "TRIPLO TURBO";
                case Item.Bola: return "BOLA";
                case Item.Muro: return "MURO";
                case Item.Lenda: return "MODO LENDA";
                case Item.Trovoada: return "TROVOADA";
                case Item.Fumo: return "FUMO";
                case Item.Picos: return "BOLA DE PICOS";
                case Item.Onda: return "ONDA DE CHOQUE";
                case Item.Intangivel: return "INTANGÍVEL";
                case Item.BolhaIma: return "BOLHA ÍMAN";
                case Item.Bomba: return "BOMBA";
                case Item.Tornado: return "TORNADO";
                case Item.BolaRolante: return "BOLA ROLANTE";
                case Item.Orbita: return "ÓRBITA";
                case Item.Laser: return "LASER";
                case Item.Lava: return "RASTO DE LAVA";
                case Item.Hipnose: return "HIPNOSE";
                case Item.Nuvem: return "NUVEM DE TROVOADA";
                case Item.TempoParado: return "TEMPO PARADO";
                case Item.Voo: return "VOO";
                case Item.Mergulho: return "MERGULHO";
                case Item.Ippon: return "IPPON";
                case Item.Refletir: return "ESCUDO ESPELHO";
                case Item.Fornada: return "FORNADA";
                case Item.Troca: return "TROCA DE LUGAR";
                case Item.Falta: return "FALTA DE MATERIAL";
                case Item.Compra: return "CARTÃO DOURADO";
                case Item.Ricochete: return "CHINELADA EM CADEIA";
                case Item.Martelada: return "MARTELADA";
                case Item.Grito: return "NOTA ALTA";
                case Item.PitStop: return "PIT STOP";
                case Item.ZonaTonta: return "CONSULTA MARCADA";
                case Item.Abanao: return "TERRAMOTO DE SALSA";
                case Item.Aura: return "AURA MÁXIMA";
                case Item.MoedasFalsas: return "MOEDAS FALSAS";
                case Item.Apagar: return "PÁGINA EM BRANCO";
            }
            return "";
        }

        public static string Icone(Item i)
        {
            switch (i)
            {
                case Item.Turbo: return "Itens/turbo";
                case Item.Escudo: return "Itens/escudo";
                case Item.Oleo: return "Itens/oleo";
                case Item.Nata: return "Itens/nata";
                case Item.Moedas: return "Itens/moedas";
                case Item.TriploTurbo: return "Itens/triplo";
                case Item.Bola: return "Itens/bola";
                case Item.Muro: return "Itens/muro";
                case Item.Lenda: return "Itens/lenda";
                case Item.Trovoada: return "Itens/trovoada";
                case Item.Fumo: return "Itens/fumo";
                case Item.Picos: return "Itens/picos";
                // v0.9u: cada poder tem o seu ícone 3D (antes repetiam os dos itens)
                case Item.Onda: return "Itens/onda";
                case Item.Bomba: return "Itens/bomba";
                case Item.Intangivel: return "Itens/intangivel";
                case Item.TempoParado: return "Itens/tempo";
                case Item.BolhaIma: return "Itens/bolhaima";
                case Item.Orbita: return "Itens/orbita";
                case Item.Tornado: return "Itens/tornado";
                case Item.Hipnose: return "Itens/hipnose";
                case Item.BolaRolante: return "Itens/rolo";
                case Item.Laser: return "Itens/laser";
                case Item.Nuvem: return "Itens/nuvem";
                case Item.Lava: return "Itens/lava";
                case Item.Voo: return "Itens/voo";
                case Item.Mergulho: return "Itens/mergulho";
                case Item.Ippon: return "Itens/ippon";
                case Item.Refletir: return "Itens/refletir";
                case Item.Fornada: return "Itens/fornada";
                case Item.Troca: return "Itens/troca";
                case Item.Falta: return "Itens/falta";
                case Item.Compra: return "Itens/compra";
                case Item.Ricochete: return "Itens/ricochete";
                case Item.Martelada: return "Itens/martelada";
                case Item.Grito: return "Itens/grito";
                case Item.PitStop: return "Itens/pitstop";
                case Item.ZonaTonta: return "Itens/zonatonta";
                case Item.Abanao: return "Itens/abanao";
                case Item.Aura: return "Itens/aura";
                case Item.MoedasFalsas: return "Itens/moedasfalsas";
                case Item.Apagar: return "Itens/apagar";
            }
            return null;
        }

        public ArcadeKart kart;
        public bool bot;
        public int jogadorN = 1;   // 1 ou 2 (multijogador local)
        public bool remoto;        // V2.2 ONLINE: kart de um amigo (os itens dele chegam pela rede; as pancadas decide-as o PC dele)
        public Item item;
        public ITMPoderes.Poder poder;   // v0.9o: poder do piloto em mão (mapas A-B); null = item normal de caixa
        public string NomeAtual { get { return poder != null ? poder.nome : Nome(item); } }
        public float escudoT, giroT, lendaT, imuneT;
        public float roletaT;      // REMAKE: a roleta da caixa (1 s) antes de poder usar o item
        public bool aSegurar;      // REMAKE: item seguro ATRÁS do kart (protege de um golpe por trás); larga-se ao soltar a tecla
        GameObject itemAtras;
        public float EscudoInicio;   // REMAKE: traço LENDA (escudo nos primeiros segundos depois da partida)
        public float refletirT;   // REMAKE: CAMISA DO BAIANO (o escudo devolve o golpe a quem te acertou)   // imuneT (v0.9o): nada lhe acerta (intangível, bolha, bola rolante, voo)
        public int cargas;
        float usarEm;
        float proximoPoder = ITMPoderes.Primeiro, inicioRecarga = 0f;
        // v0.9n: 0..1 até o poder único voltar (para o HUD encher a caixa); 1 = tem o poder
        public float CargaPoder { get { if (item != Item.Nada) return 1f; if (proximoPoder > 1e6f) return 0f; return Mathf.Clamp01((ITMPista.TempoCorrida - inicioRecarga) / Mathf.Max(1f, proximoPoder - inicioRecarga)); } }   // v0.9i: poder único (mapas de ponto A a B); v0.9n: só aos 18 s
        GameObject bolha;

        public bool Ocupado { get { return item != Item.Nada; } }

        void Awake() { if (kart == null) kart = GetComponent<ArcadeKart>(); }

        // Item ao calhas, melhor para quem vai atrás (como no Mario Kart).
        // v0.9o: as caixas dos circuitos também dão algumas MECÂNICAS NOVAS dos poderes (onda, bolha, bomba, tornado, órbita;
        // e o VOO e o MERGULHO para quem vai lá atrás, para apanhar os da frente)
        // V2.1p: as caixas já NÃO dão os 8 poderes das personagens (Onda, Bolha íman, Bomba, Tornado, Órbita, Voo, Mergulho,
        // Hipnose): assim cada poder é mesmo único. Ficam 11 itens normais.
        static readonly Item[] Frente = { Item.Oleo, Item.Bola, Item.Muro, Item.Escudo, Item.Fumo, Item.Turbo };
        static readonly float[] PFrente = { 20, 20, 15, 15, 15, 8 };
        static readonly Item[] Meio = { Item.Bola, Item.Nata, Item.Turbo, Item.TriploTurbo, Item.Oleo, Item.Fumo, Item.Muro, Item.Escudo, Item.Picos };
        static readonly float[] PMeio = { 17, 15, 12, 11, 10, 9, 8, 8, 10 };
        static readonly Item[] Tras = { Item.TriploTurbo, Item.Lenda, Item.Picos, Item.Nata, Item.Turbo, Item.Bola, Item.Trovoada, Item.Escudo };
        static readonly float[] PTras = { 20, 14, 13, 13, 12, 10, 12, 6 };

        static Item Pesar(Item[] itens, float[] pesos)
        {
            float soma = 0f; foreach (var p in pesos) soma += p;
            float r = Random.value * soma;
            for (int i = 0; i < itens.Length; i++) { r -= pesos[i]; if (r <= 0f) return itens[i]; }
            return itens[itens.Length - 1];
        }

        // V2.1 CAÇADA (modo história): as caixas só dão ataques
        static readonly Item[] Ataques = { Item.Bola, Item.Oleo, Item.Bomba, Item.Fumo, Item.Tornado, Item.Picos, Item.Nata };
        static readonly float[] PAtaques = { 25, 15, 15, 12, 12, 8, 13 };

        // REMAKE: QUANDO SE GANHA O QUÊ — conta a posição E a DISTÂNCIA ao 1.º (como no Mario Kart 8): quem vai em 4.º mas
        // a 250 m do líder recebe itens de quem vai lá atrás; quem vai em 4.º colado ao 1.º recebe itens do meio.
        public static Item SortearPara(ArcadeKart k, int posicao, int total)
        {
            var p = ITMPista.Atual;
            if (p == null || k == null || total <= 1 || ITMHistoria.EmCacada) return Sortear(posicao, total);
            var cl = p.Classificacao();
            float gap = cl.Count > 0 && cl[0] != null ? Mathf.Max(0f, p.MetrosDe(cl[0]) - p.MetrosDe(k)) : 0f;
            float pos = (posicao - 1f) / (total - 1f);
            float atras = Mathf.Clamp01(Mathf.Max(pos * 0.7f, gap / 260f));
            if (posicao == 1) atras = 0f;
            Item ev; if (ITMEventoSemana.Item(out ev)) return ev;
            if (atras > 0.6f) return Pesar(Tras, PTras);
            if (atras > 0.25f) return Pesar(Meio, PMeio);
            return Pesar(Frente, PFrente);
        }

        public static Item Sortear(int posicao, int total)
        {
            if (ITMHistoria.EmCacada) return Pesar(Ataques, PAtaques);
            Item ev; if (ITMEventoSemana.Item(out ev)) return ev;   // V2.1l: regra do evento da semana
            float atras = total > 1 ? (posicao - 1f) / (total - 1f) : 0f; // 0 = 1.º, 1 = último
            if (atras > 0.6f) return Pesar(Tras, PTras);
            if (atras > 0.25f) return Pesar(Meio, PMeio);
            return Pesar(Frente, PFrente);
        }

        // Protegido de ataques (escudo ou modo lenda)?
        public bool Protegido { get { return escudoT > 0f || lendaT > 0f || imuneT > 0f; } }

        public void Receber(Item i)
        {
            if (remoto) return;   // o amigo apanha as caixas no PC dele
            poder = null;
            item = i;
            roletaT = bot ? 0f : 1.0f;   // REMAKE: a roleta gira 1 s no HUD antes de o item ficar pronto
            cargas = i == Item.TriploTurbo ? 3 : 1;
            usarEm = Time.time + Random.Range(1.2f, 4f);
            if (!bot) ITMSons.Caixa();
        }

        void Update()
        {
            if (imuneT > 0f) imuneT -= Time.deltaTime;
            if (EscudoInicio > 0f && ITMPista.Atual != null && ITMPista.Atual.Comecou)
            {
                escudoT = Mathf.Max(escudoT, EscudoInicio); EscudoInicio = 0f;
                MostrarEscudo(new Color(1f, 0.6f, 0.2f, 0.35f));
            }
            if (refletirT > 0f) refletirT -= Time.deltaTime;
            if (roletaT > 0f) { roletaT -= Time.deltaTime; if (roletaT <= 0f && !bot) ITMSons.Caixa(); }
            if (escudoT > 0f)
            {
                escudoT -= Time.deltaTime;
                if (bolha != null) bolha.transform.Rotate(0, 90 * Time.deltaTime, 0);
                if (escudoT <= 0f && bolha != null) Destroy(bolha);
            }
            if (lendaT > 0f)
            {
                lendaT -= Time.deltaTime;
                ITMPowerups.AtualizarLenda(this);
                if (lendaT <= 0f) ITMPowerups.FimLenda(this);
            }
            if (giroT > 0f)
            {
                giroT -= Time.deltaTime;
                // o pião é só visual: o kart (e a câmara) continuam virados para onde estavam
                float k = 1f - Mathf.Clamp01(giroT / giroDur);
                float ang = (1f - (1f - k) * (1f - k)) * 720f;
                var q = Quaternion.Euler(0f, ang, 0f);
                giroQ = q;   // aplicado no LateUpdate (depois de o ArcadeKart pôr as rodas no sítio)
                if (kart != null && kart.Rigidbody != null) kart.Rigidbody.angularVelocity = Vector3.zero;
                if (giroT <= 0f)
                {
                    FimGiro();
                    bool acabou = !bot && ITMPista.Atual != null && ITMPista.Atual.JogadorTerminou;
                    if (kart != null && !acabou && !ITMDano.Partido(kart)) kart.SetCanMove(true);
                }
            }

            if (remoto) return;   // V2.2: o kart de um amigo não usa nada sozinho (espera pela rede)
            if (item == Item.Nada && ITMPoderes.Ativo && ITMPista.TempoCorrida > 0f && ITMPista.TempoCorrida >= proximoPoder)
            {
                var pd = ITMPoderes.Para(this);
                item = pd.icone; poder = pd; cargas = Mathf.Max(1, pd.cargas);
                usarEm = Time.time + Random.Range(1.2f, 4f);
                if (!bot) ITMSons.Caixa();
                proximoPoder = float.MaxValue;
                Msg("PODER PRONTO: " + pd.nome);
            }
            if (item == Item.Nada || giroT > 0f) return;
            if (!bot)
            {
                // ESPAÇO passou a ser salto/drift: o item usa-se no E (jogador 2: ENTER)
                // REMAKE: nata, bola e óleo podem ficar SEGUROS atrás do kart enquanto a tecla está carregada (protegem de
                // um golpe por trás) e saem ao soltar; a carregar em TRÁS ao soltar, a nata e a bola vão para trás.
                if (roletaT > 0f || ITMPausa.Pausado || ITMPista.TempoCorrida <= 0f) { }
                else if (poder == null && Arrastavel(item))
                {
                    if (!aSegurar && ITMConducao.BotaoItem(jogadorN)) { aSegurar = true; MostrarAtras(true); }
                    else if (aSegurar && !ITMConducao.ItemPremido(jogadorN))
                    {
                        aSegurar = false; MostrarAtras(false);
                        ITMPowerups.ParaTras = item != Item.Oleo && ITMConducao.TrasPremido(jogadorN);
                        Usar();
                        ITMPowerups.ParaTras = false;
                    }
                    else if (aSegurar && itemAtras != null && kart != null)
                        itemAtras.transform.SetPositionAndRotation(kart.transform.position - kart.transform.forward * 2.1f + Vector3.up * 0.6f, kart.transform.rotation);
                }
                else if (ITMConducao.BotaoItem(jogadorN)) Usar();
            }
            else if (Time.time > usarEm)
            {
                // REMAKE: um bot em 1.º lugar atira a nata/bola para TRÁS (como faria um jogador)
                var pb = ITMPista.Atual;
                ITMPowerups.ParaTras = (item == Item.Nata || item == Item.Bola) && pb != null && kart != null && pb.Posicao(kart) == 1 && Random.value < 0.7f;
                Usar();
                ITMPowerups.ParaTras = false;
            }
        }

        // mensagem no ecrã do jogador certo
        void Msg(string t)
        {
            if (bot) return;
            if (jogadorN == 2) ITMMultijogador.Mensagem2(t);
            else ITMPista.Mensagem(t);
        }

        public void Usar()
        {
            // V2.2 ONLINE: o meu item/poder aparece também no meu kart nos PCs dos amigos
            if (!bot && !remoto && jogadorN == 1 && ITMOnline.EmCorrida) ITMOnlineCorrida.ItemUsado(poder != null ? poder.icone : item, poder != null);
            if (poder != null) { UsarPoder(); return; }
            var i = item;
            if (!bot)
            {
                var st = ITMEventos.De(jogadorN);
                st.itensUsados++;
                if (i != Item.Turbo && i != Item.Escudo && i != Item.Moedas && i != Item.TriploTurbo && i != Item.Lenda) st.usouItemDeAtaque = true;
                var pista = ITMPista.Atual;
                if (i == Item.Trovoada && pista != null && kart != null && pista.Posicao(kart) >= pista.TotalCorredores) st.trovoadaEmUltimo = true;
            }
            cargas--;
            if (!bot) { ITMSons.Poder(i, true); ITMVozes.Jogador(jogadorN, "cor", 0.9f); }
            else if (kart != null) ITMSons.Poder(i, false, kart.transform.position);   // V2.1r: os itens dos bots ouvem-se pela distância   // v0.9o: som do item; v0.9v: o piloto fala quase sempre
            if (cargas <= 0) item = Item.Nada;
            if (cargas <= 0 && ITMPoderes.Ativo) { inicioRecarga = ITMPista.TempoCorrida; proximoPoder = inicioRecarga + 55f; }
            else usarEm = Time.time + Random.Range(0.6f, 1.5f);
            switch (i)
            {
                case Item.Turbo:
                    ITMMoeda.Turbo(kart, 11f, 2.2f, "item");
                    Msg("TURBO!");
                    break;
                case Item.Escudo:
                    escudoT = 9f;
                    if (bolha == null) bolha = CriarBolha();
                    Msg("ESCUDO!");
                    break;
                case Item.Oleo:
                    ITMOleo.Largar(kart);
                    break;
                case Item.Nata:
                    ITMNata.Lancar(kart);
                    Msg("NATA LANÇADA!");
                    break;
                case Item.Moedas:
                    ITMPista.ApanhouMoeda(kart, 3);
                    Msg("+3 MOEDAS!");
                    break;
                case Item.TriploTurbo:
                    ITMMoeda.Turbo(kart, 10f, 1.6f, "item");
                    Msg(cargas > 0 ? "TURBO! (" + cargas + ")" : "TURBO!");
                    break;
                case Item.Bola:
                    ITMPowerups.Bola(kart);
                    Msg("REMATE!");
                    break;
                case Item.Muro:
                    ITMPowerups.Muro(kart);
                    Msg("MURO!");
                    break;
                case Item.Fumo:
                    ITMPowerups.Fumo(kart);
                    Msg("FUMO!");
                    break;
                case Item.Picos:
                    ITMPowerups.Picos(kart);
                    Msg("BOLA DE PICOS LANÇADA!");
                    break;
                case Item.Trovoada:
                    ITMPowerups.Trovoada(kart);
                    break;
                case Item.Lenda:
                    lendaT = 7f;
                    ITMPowerups.InicioLenda(this);
                    Msg("MODO LENDA!");
                    break;
                // v0.9o: mecânicas novas nas caixas (versões um pouco mais fracas do que os poderes dos pilotos)
                case Item.Onda: ITMPoderesFX.Onda(this, 7f, 8f); Msg("ONDA DE CHOQUE!"); break;
                case Item.BolhaIma: ITMPoderesFX.BolhaIma(this, 5f, 6f); Msg("BOLHA ÍMAN!"); break;
                case Item.Bomba: ITMPoderesFX.Bomba(this, 9f, new Color(0.9f, 0.1f, 0.12f)); Msg("BOMBA!"); break;
                case Item.Tornado: ITMPoderesFX.Tornado(this, 50f, new Color(1f, 0.35f, 0.1f)); Msg("TORNADO!"); break;
                case Item.Orbita: ITMPoderesFX.Orbita(this, 8f); Msg("ÓRBITA!"); break;
                case Item.Voo: ITMPoderesFX.Voo(this, 4f); Msg("A VOAR!"); break;
                case Item.Mergulho: ITMPoderesFX.Mergulho(this); Msg("MERGULHO!"); break;
                case Item.Ippon: ITMPoderesFX.Ippon(this); break;
                case Item.Hipnose: ITMPoderesFX.Hipnose(this, 2, 3f); break;
            }
        }

        // v0.9o: usa o PODER do piloto — faz todos os passos (projéteis repetidos saem com um bocadinho de intervalo)
        void UsarPoder()
        {
            var p = poder;
            if (!bot)
            {
                var st = ITMEventos.De(jogadorN);
                st.itensUsados++; st.poderes++; st.usouItemDeAtaque = true;
                ITMProgresso.Marcar("poder_" + ITMSkins.Base(ITMPoderes.IdPara(this)));
                var pista = ITMPista.Atual;
                foreach (var ps in p.passos)
                    if (ps.tipo == Item.Trovoada && pista != null && kart != null && pista.Posicao(kart) >= pista.TotalCorredores) st.trovoadaEmUltimo = true;
            }
            cargas--;
            if (cargas <= 0)
            {
                item = Item.Nada; poder = null;
                inicioRecarga = ITMPista.TempoCorrida; proximoPoder = inicioRecarga + p.recarga;
            }
            else usarEm = Time.time + Random.Range(0.6f, 1.5f);
            Msg(p.nome + (cargas > 0 ? " (" + cargas + ")" : "") + "!");
            if (!bot && kart != null) ITMPoderAnuncio.Onda(kart.transform, new Color(1f, 0.82f, 0.25f));   // v0.9q: sem cartão (usar e pronto)
            var pj = ITMPista.Atual != null ? ITMPista.Atual.KartJogador : null;
            bool perto = !bot || (pj != null && kart != null && (kart.transform.position - pj.transform.position).sqrMagnitude < 1600f);
            if (perto && p.passos != null && p.passos.Length > 0 && kart != null) ITMSons.Poder(p.passos[0].tipo, !bot, kart.transform.position);   // v0.9o: som de cada poder (os bots só perto de ti)
            StartCoroutine(Executar(p));
        }

        System.Collections.IEnumerator Executar(ITMPoderes.Poder p)
        {
            foreach (var ps in p.passos)
            {
                for (int n = 0; n < Mathf.Max(1, ps.vezes); n++)
                {
                    if (kart == null) yield break;
                    switch (ps.tipo)
                    {
                        case Item.Turbo: ITMMoeda.Turbo(kart, ps.forca, ps.dur, "item"); break;
                        case Item.Escudo:
                            escudoT = Mathf.Max(escudoT, ps.dur);
                            if (bolha == null) bolha = CriarBolha();
                            break;
                        case Item.Lenda: lendaT = ps.dur; ITMPowerups.InicioLenda(this); break;
                        case Item.Moedas: ITMPista.ApanhouMoeda(kart, ps.vezes); n = ps.vezes; break;
                        case Item.Oleo: ITMOleo.Largar(kart); break;
                        case Item.Nata: ITMNata.Lancar(kart); break;
                        case Item.Bola: ITMPowerups.Bola(kart); break;
                        case Item.Muro: ITMPowerups.Muro(kart); break;
                        case Item.Fumo: ITMPowerups.Fumo(kart); break;
                        case Item.Picos: ITMPowerups.Picos(kart); break;
                        case Item.Trovoada: ITMPowerups.Trovoada(kart); break;
                        // v0.9o: mecânicas novas (forca e dur têm o significado de cada uma, ver ITMPoderes)
                        case Item.Onda: ITMPoderesFX.Onda(this, ps.forca, ps.dur); break;
                        case Item.Intangivel: ITMPoderesFX.Intangivel(this, ps.dur); break;
                        case Item.BolhaIma: ITMPoderesFX.BolhaIma(this, ps.dur, ps.forca); break;
                        case Item.Bomba: ITMPoderesFX.Bomba(this, ps.forca, new Color(0.9f, 0.1f, 0.12f)); break;
                        case Item.Tornado: ITMPoderesFX.Tornado(this, ps.forca, new Color(1f, 0.35f, 0.1f), ps.dur <= 0f); break;   // V2.1p: dur > 0 = pára no 1.º kart
                        case Item.BolaRolante: ITMPoderesFX.BolaRolante(this, ps.dur); break;
                        case Item.Orbita: ITMPoderesFX.Orbita(this, ps.dur); break;
                        case Item.Laser: ITMPoderesFX.Laser(this, ps.forca); break;
                        case Item.Lava: ITMPoderesFX.Lava(this, ps.forca, ps.dur, 9f); break;   // V2.1r: o rasto de lava dura 9 s (eram 6)
                        case Item.Hipnose: ITMPoderesFX.Hipnose(this, Mathf.RoundToInt(ps.forca), ps.dur); break;
                        case Item.Nuvem: ITMPoderesFX.Nuvem(this, ps.dur, ps.forca); break;
                        case Item.TempoParado: ITMPoderesFX.TempoParado(this, ps.dur); break;
                        case Item.Voo: ITMPoderesFX.Voo(this, ps.dur); break;
                        case Item.Mergulho: ITMPoderesFX.Mergulho(this); break;
                        case Item.Ippon: ITMPoderesFX.Ippon(this); break;
                        // REMAKE: poderes novos (forca/dur com o significado de cada um, ver ITMPoderes)
                        case Item.Refletir: ITMPoderesRK.Refletir(this, ps.dur); break;
                        case Item.Fornada: ITMPoderesRK.Fornada(this); break;
                        case Item.Troca: ITMPoderesRK.Troca(this); break;
                        case Item.Falta: ITMPoderesRK.Falta(this, Mathf.RoundToInt(ps.forca), ps.dur); break;
                        case Item.Compra: ITMPoderesRK.Compra(this); break;
                        case Item.Ricochete: ITMPoderesRK.Ricochete(this, Mathf.RoundToInt(ps.forca)); break;
                        case Item.Martelada: ITMPoderesRK.Martelada(this, ps.forca); break;
                        case Item.Grito: ITMPoderesRK.Grito(this, ps.forca, ps.dur); break;
                        case Item.PitStop: ITMPoderesRK.PitStop(this); break;
                        case Item.ZonaTonta: ITMPoderesRK.ZonaTonta(this, ps.forca, ps.dur); break;
                        case Item.Abanao: ITMPoderesRK.Abanao(this, ps.forca); break;
                        case Item.Aura: ITMPoderesRK.Aura(this, ps.forca, ps.dur); break;
                        case Item.MoedasFalsas: ITMPoderesRK.MoedasFalsas(this, Mathf.RoundToInt(ps.forca), ps.dur); break;
                        case Item.Apagar: ITMPoderesRK.Apagar(this, Mathf.RoundToInt(ps.forca)); break;
                    }
                    if (ps.vezes > 1 && ps.tipo != Item.Moedas) yield return new WaitForSeconds(0.35f);
                }
            }
        }

        // V2.2 ONLINE: um amigo usou um item/poder (chega pela rede): faz o mesmo no kart dele, aqui
        public void UsarRemoto(Item i, bool ePoder)
        {
            if (!remoto || kart == null || i == Item.Nada) return;
            if (ePoder)
            {
                var pd = ITMPoderes.Para(this);
                if (pd == null) return;
                poder = pd; item = pd.icone; cargas = 1;
            }
            else { poder = null; item = i; cargas = 1; }
            Usar();
        }

        // o amigo levou com alguma coisa no PC dele: aqui só se vê o pião
        public void GiroRemoto(float dur)
        {
            if (!remoto || kart == null || giroT > 0f) return;
            if (escudoT > 0f) { escudoT = 0f; if (bolha != null) Destroy(bolha); }
            giroT = giroDur = Mathf.Max(0.3f, dur);
            IniciarGiro();
            var ap = ITMAnimPiloto.De(kart);
            if (ap != null) ap.Tocar(ITMAnimPiloto.Tipo.Tonto, giroDur);
        }

        public void FimEscudoRemoto()
        {
            escudoT = 0f;
            if (bolha != null) Destroy(bolha);
        }

        // Foi atingido (nata, óleo, bola...): o escudo protege, senão faz um pião.
        // "atacante" e "arma" servem para as estatísticas (desafios e conquistas).
        public void Atingido(ArcadeKart atacante = null, string arma = null, float dur = GiroDur)
        {
            if (remoto) return;   // V2.2: quem decide se o amigo foi atingido é o PC dele
            bool euOnline = !bot && jogadorN == 1 && ITMOnline.EmCorrida;
            if (lendaT > 0f || imuneT > 0f) return;
            if (aSegurar && item != Item.Nada)   // REMAKE: o item seguro atrás leva com o golpe
            {
                aSegurar = false; MostrarAtras(false); item = Item.Nada; cargas = 0;
                Msg("O ITEM DE TRÁS PROTEGEU-TE!");
                if (!bot) ITMEventos.De(jogadorN).bloqueiosAtras++;
                return;
            }
            if (escudoT > 0f)
            {
                escudoT = 0f;
                if (bolha != null) Destroy(bolha);
                if (refletirT > 0f && atacante != null && atacante != kart) { refletirT = 0f; ITMPowerups.Atingir(atacante, kart, "reflexo", 1.2f); Msg("DEVOLVIDO!"); if (!bot) ITMEventos.De(jogadorN).refletidos++; }
                if (euOnline) ITMOnlineCorrida.EscudoPartiu();
                Msg("O ESCUDO SALVOU-TE!");
                if (!bot) ITMEventos.De(jogadorN).escudoSalvou++;
                return;
            }
            if (giroT > 0f) return;
            if (euOnline) ITMOnlineCorrida.FuiAtingido(atacante, arma, dur);
            ITMDano.Golpe(kart, arma == "tnt" || arma == "esmagador" || arma == "comboio" ? 1.2f : 1f);   // v0.9o: pancada forte = perde uma peça
            if (!bot) { ITMEventos.De(jogadorN).atingido++; ITMVozes.Jogador(jogadorN, "dan", 1f); }   // v0.9v: o piloto queixa-se
            int quem = ITMEventos.Jogador(atacante);
            if (quem > 0 && atacante != kart)
            {
                var sa = ITMEventos.De(quem);
                sa.acertos++;
                ITMVozes.Jogador(quem, "vit", 0.8f);   // v0.9v: quem acertou goza (riso)
                if (arma == "bola") sa.acertosBola++;
            }
            var cond = kart != null ? kart.GetComponent<ITMConducao>() : null;
            if (cond != null) cond.PerderMoedas(1);   // v0.9o: perde 1 moeda (eram 2)
            giroT = giroDur = Mathf.Max(0.3f, dur);
            if (kart != null)
            {
                kart.SetCanMove(false);
                var rb = kart.Rigidbody;
                if (rb != null) { rb.linearVelocity *= 0.65f; rb.angularVelocity = Vector3.zero; }   // v0.9o: guarda 65 % da velocidade (era 50 %)
                IniciarGiro();
                var ap = ITMAnimPiloto.De(kart);
                if (ap != null) ap.Tocar(ITMAnimPiloto.Tipo.Tonto, giroDur);
            }
            if (atacante != null && atacante != kart)
            {
                var aa = ITMAnimPiloto.De(atacante);
                if (aa != null) aa.Tocar(ITMAnimPiloto.Tipo.Festejar, 1f);
            }
            if (!bot) { Msg("UPS!"); ITMSons.Impacto(); }
        }

        // ---- pião visual: roda só as peças visíveis (não os colisores nem as rodas da física)
        const float GiroDur = 1.2f;   // v0.9o: pancadas mais leves (era 1,6 s; o Mario Kart World também suavizou)
        float giroDur = GiroDur;
        // v0.6.6: o pião roda TODAS as peças visíveis à volta do centro do kart — também as rodas, que estão dentro do
        // objeto que tem os colisores das rodas (antes ficavam paradas: "as rodas não giram com o carro").
        struct PecaGiro { public Transform t; public Vector3 pos, posK; public Quaternion rot, rotK; }
        readonly List<PecaGiro> giro = new List<PecaGiro>();
        Quaternion giroQ = Quaternion.identity;

        void IniciarGiro()
        {
            FimGiro();
            giroQ = Quaternion.identity;
            foreach (Transform f in kart.transform) Juntar(f);
        }

        void Juntar(Transform f)
        {
            if (f.GetComponentInChildren<Camera>(true) != null) return;
            if (f.GetComponentInChildren<Collider>(true) == null)
            {
                var kt = kart.transform;
                giro.Add(new PecaGiro { t = f, pos = f.localPosition, rot = f.localRotation,
                                        posK = kt.InverseTransformPoint(f.position), rotK = Quaternion.Inverse(kt.rotation) * f.rotation });
                return;
            }
            if (f.GetComponent<Collider>() != null) return;          // o próprio colisor não se mexe
            foreach (Transform filho in f) Juntar(filho);
        }

        void LateUpdate()
        {
            if (giroT <= 0f || giro.Count == 0 || kart == null) return;
            var kt = kart.transform;
            foreach (var g in giro)
            {
                if (g.t == null) continue;
                g.t.SetPositionAndRotation(kt.TransformPoint(giroQ * g.posK), kt.rotation * (giroQ * g.rotK));
            }
        }

        void FimGiro()
        {
            foreach (var g in giro) if (g.t != null) { g.t.localPosition = g.pos; g.t.localRotation = g.rot; }
            giro.Clear();
        }

        void OnDisable() { FimGiro(); MostrarAtras(false); aSegurar = false; }

        static bool Arrastavel(Item i) { return i == Item.Nata || i == Item.Bola || i == Item.Oleo; }

        void MostrarAtras(bool ver)
        {
            if (!ver) { if (itemAtras != null) Destroy(itemAtras); itemAtras = null; return; }
            if (itemAtras != null || kart == null) return;
            itemAtras = new GameObject("ItemAtras"); itemAtras.layer = 2;
            Color c = item == Item.Nata ? new Color(1f, 0.78f, 0.3f) : item == Item.Oleo ? new Color(0.12f, 0.1f, 0.08f) : Color.white;
            ITMPowerups.Peca(item == Item.Nata ? PrimitiveType.Cylinder : PrimitiveType.Sphere, itemAtras.transform, Vector3.zero,
                             item == Item.Nata ? new Vector3(0.9f, 0.18f, 0.9f) : Vector3.one * 0.9f, c);
        }

        // REMAKE: escudo com outra cor (CAMISA DO BAIANO = dourado)
        public void MostrarEscudo(Color cor)
        {
            if (bolha == null) bolha = CriarBolha();
            var r = bolha.GetComponent<Renderer>(); if (r != null) { if (r.sharedMaterial.HasProperty("_Forca")) cor.a = 0.95f; r.sharedMaterial.color = cor; }
        }

        // REMAKE: PÁGINA EM BRANCO — perde o item (ou o poder, que volta a carregar desde o início)
        public bool Apagar()
        {
            if (item == Item.Nada) return false;
            if (poder != null) { inicioRecarga = ITMPista.TempoCorrida; proximoPoder = inicioRecarga + poder.recarga; poder = null; }
            item = Item.Nada; cargas = 0;
            Msg("APAGARAM-TE O ITEM!");
            return true;
        }

        GameObject CriarBolha()
        {
            var b = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            b.name = "Escudo";
            Destroy(b.GetComponent<Collider>());
            b.transform.SetParent(transform, false);
            b.transform.localPosition = new Vector3(0, 0.6f, 0);
            b.transform.localScale = new Vector3(2.4f, 2.0f, 2.8f);
            // 22/12: era um disco azul liso; agora é uma bolha de vidro (forte no contorno, quase transparente ao centro)
            var sh = Resources.Load<Shader>("ITM_Shaders/ITM_Bolha"); bool vidro = sh != null;
            if (!vidro) sh = Shader.Find("Sprites/Default");
            var m = new Material(sh);
            m.color = vidro ? new Color(0.35f, 0.80f, 1f, 0.95f) : new Color(0.35f, 0.75f, 1f, 0.28f);
            if (vidro) { m.SetFloat("_Forca", 1.9f); m.SetFloat("_Iris", 0.18f); }
            b.GetComponent<Renderer>().sharedMaterial = m;
            b.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            return b;
        }
    }
}
