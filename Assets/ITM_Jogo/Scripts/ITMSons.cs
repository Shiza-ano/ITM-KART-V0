using UnityEngine;

namespace ITMJogo
{
    // V2.1q VOLUMES DAS OPÇÕES (pedido dos testers): MÚSICA, EFEITOS e VOZES, de 0 a 100 %. Valores por omissão já
    // mais baixos na música (75 %; o menu ainda leva × 0,8) — os testers diziam que a música estava alta.
    public static class ITMAudio
    {
        public static float Musica { get { return PlayerPrefs.GetFloat("ITM_VolMusica", 0.4f); } set { PlayerPrefs.SetFloat("ITM_VolMusica", Mathf.Clamp01(value)); Aplicar(); } }
        public static float Efeitos { get { return PlayerPrefs.GetFloat("ITM_VolEfeitos", 0.85f); } set { PlayerPrefs.SetFloat("ITM_VolEfeitos", Mathf.Clamp01(value)); Aplicar(); } }
        public static float Vozes { get { return PlayerPrefs.GetFloat("ITM_VolVozes", 1f); } set { PlayerPrefs.SetFloat("ITM_VolVozes", Mathf.Clamp01(value)); Aplicar(); } }
        public const float MenuMusica = 0.8f;   // a música do menu um pouco mais baixa que a das corridas
        public static void Aplicar() { KartGame.KartSystems.ArcadeEngineAudio.VolumeDrift = 0.3f * Efeitos; PlayerPrefs.Save(); }
        [RuntimeInitializeOnLoadMethod] static void Arranque() { KartGame.KartSystems.ArcadeEngineAudio.VolumeDrift = 0.3f * Efeitos; }
    }

    // Sons curtos dos menus e das moedas, criados por código (não precisam de ficheiros de áudio).
    public static class ITMSons
    {
        static AudioSource fonte;
        static AudioClip clique, passar, moeda, caixa, fanfarra, triste, compra, erro;
        static float ultimoPassar;
        // v0.9v: volume dos efeitos (deriva, caixas, avisos...) abaixo da música; o clique dos botões está desligado por agora
        public const float Efeitos = 0.5f;
        public static bool CliqueLigado = true;   // V2.1q: de volta, bem baixinho (pedido dos testers: "sutil como o pop das personagens")

        static AudioSource Fonte()
        {
            if (fonte == null)
            {
                var go = new GameObject("ITM_SonsUI");
                Object.DontDestroyOnLoad(go);
                fonte = go.AddComponent<AudioSource>();
                fonte.playOnAwake = false;
                fonte.spatialBlend = 0f;
                fonte.ignoreListenerPause = true;
            }
            fonte.volume = Efeitos * ITMAudio.Efeitos;   // V2.1q: volume dos EFEITOS das opções
            return fonte;
        }

        // Gera um "bip" com frequência que desliza de f0 para f1.
        static AudioClip Bip(string nome, float dur, float f0, float f1, float vol, bool quadrada)
        {
            int sr = 44100, n = Mathf.CeilToInt(sr * dur);
            var d = new float[n];
            double fase = 0;
            for (int i = 0; i < n; i++)
            {
                float t = (float)i / n;
                float f = Mathf.Lerp(f0, f1, t);
                fase += 2 * Mathf.PI * f / sr;
                float s = Mathf.Sin((float)fase);
                if (quadrada) s = Mathf.Sign(s) * 0.6f;
                float env = Mathf.Min(1f, t * 40f) * Mathf.Pow(1f - t, 2f);
                d[i] = s * env * vol;
            }
            var c = AudioClip.Create(nome, n, 1, sr, false);
            c.SetData(d, 0);
            return c;
        }

        // v0.9v: sons gravados (Resources/ITM_Sons); se faltar o ficheiro fica o som sintetizado
        static readonly System.Collections.Generic.Dictionary<string, AudioClip> ficheiros = new System.Collections.Generic.Dictionary<string, AudioClip>();
        static AudioClip Ficheiro(string nome)
        {
            AudioClip c;
            if (!ficheiros.TryGetValue(nome, out c)) { c = Resources.Load<AudioClip>("ITM_Sons/" + nome); ficheiros[nome] = c; }
            return c;
        }

        public static void Clique()
        {
            if (!CliqueLigado) return;   // v0.9v: desligado a pedido (o som continua em Resources/ITM_Sons/clique.ogg)
            // V2.1s: cliques dos testers (click-normal1/2) para os botões normais, alternados
            var cn = Ficheiro(Random.value < 0.5f ? "clique_normal1" : "clique_normal2");
            if (cn != null) { Fonte().PlayOneShot(cn, 0.45f); return; }
            var f = Ficheiro("clique");
            if (f != null) { Fonte().PlayOneShot(f, 0.16f); return; }   // V2.1r: mais subtil (testers)
            if (clique == null) clique = Bip("clique", 0.09f, 880f, 1320f, 0.35f, false);
            Fonte().PlayOneShot(clique);
        }

        // v0.9v: o kart partiu-se (o do jogador alto; os outros mais baixo)
        public static void KartDestruido(bool meu)
        {
            var f = Ficheiro("kart_destruido");
            if (f != null) Fonte().PlayOneShot(f, meu ? 1f : 0.35f);
            else if (meu) Erro();
        }

        static AudioClip bipContagem, bipPartir;
        // bips da contagem 3-2-1 e do PARTIR!
        public static void Contagem(bool partir)
        {
            if (bipContagem == null) bipContagem = Bip("contagem", 0.22f, 660f, 660f, 0.3f, true);
            if (bipPartir == null) bipPartir = Bip("partir", 0.45f, 990f, 990f, 0.32f, true);
            Fonte().PlayOneShot(partir ? bipPartir : bipContagem);
        }

        // V2.1q (testers): pancadas — TOQUE leve (sem dano) e IMPACTO com dano têm sons diferentes; e um "whoosh" baixinho
        // em qualquer turbo. Sintetizados (ruído filtrado), sem ficheiros.
        static AudioClip toque, impacto, boost, pontape;
        static float ultimoToque, ultimoBoost;
        static AudioClip Ruido(string nome, float dur, float grave, float vol, float subida)
        {
            int sr = 44100, n = Mathf.CeilToInt(sr * dur);
            var d = new float[n]; var rng = new System.Random(nome.GetHashCode());
            float lp = 0f;
            for (int i = 0; i < n; i++)
            {
                float t = (float)i / n;
                float w = (float)(rng.NextDouble() * 2 - 1);
                float a = Mathf.Lerp(grave, grave * subida, t);   // filtro passa-baixo que abre/fecha
                lp += (w - lp) * a;
                float env = Mathf.Min(1f, t * 60f) * Mathf.Pow(1f - t, 2.2f);
                d[i] = lp * env * vol + Mathf.Sin(i * 2f * Mathf.PI * 70f / sr) * env * vol * 0.6f * (1f - t);
            }
            var c = AudioClip.Create(nome, n, 1, sr, false); c.SetData(d, 0); return c;
        }
        public static void Toque()
        {
            if (Time.unscaledTime - ultimoToque < 0.25f) return; ultimoToque = Time.unscaledTime;
            if (toque == null) toque = Ruido("toque", 0.16f, 0.08f, 0.9f, 0.5f);
            Fonte().PlayOneShot(toque, 0.8f);
        }
        public static void Impacto()
        {
            ultimoToque = Time.unscaledTime;
            if (impacto == null) impacto = Ruido("impacto", 0.5f, 0.45f, 1.3f, 0.12f);
            Fonte().PlayOneShot(impacto, 1f);
            if (miniExpC == null) miniExpC = Som("miniexp", 0.35f, 180f, 60f, 0.8f, 0f, 0f, false, 70f, 0.6f, 300f);
            Fonte().PlayOneShot(miniExpC, 0.35f);   // V2.1r: mais "peso" na pancada
        }
        // V2.1r: turbo sem item = RAJADA DE VENTO (era um "swipe" que nem se notava). Os dos outros ouvem-se pela distância.
        public static void Boost(float vol = 1f)
        {
            if (Time.unscaledTime - ultimoBoost < 0.25f) return; ultimoBoost = Time.unscaledTime;
            var fb = Ficheiro("boost_normal");   // V2.1s: som do tester
            if (fb != null) { Fonte().PlayOneShot(fb, 0.6f * vol); return; }
            if (boost == null)
            {
                int sr = 44100, n = (int)(sr * 0.8f); var d = new float[n]; var rng = new System.Random(7); float lp = 0f, lp2 = 0f;
                for (int i = 0; i < n; i++)
                {
                    float t = (float)i / n;
                    float w = (float)(rng.NextDouble() * 2 - 1);
                    lp += (w - lp) * Mathf.Lerp(0.06f, 0.32f, Mathf.Sin(t * Mathf.PI));   // o "vento" abre e fecha
                    lp2 += (lp - lp2) * 0.5f;
                    float env = Mathf.Min(1f, t * 12f) * Mathf.Pow(1f - t, 1.4f);
                    d[i] = (lp - lp2 * 0.6f) * env * 1.6f;
                }
                boost = AudioClip.Create("boost", n, 1, sr, false); boost.SetData(d, 0);
            }
            Fonte().PlayOneShot(boost, 0.65f * vol);
        }

        // V2.1r: sons com TOM (mini-turbo a subir de nível, frutas em combo, moedas): fontes próprias com pitch
        static readonly AudioSource[] tons = new AudioSource[4]; static int tomI;
        static void Tom(AudioClip c, float pitch, float vol)
        {
            if (c == null) return;
            var f = tons[tomI];
            if (f == null)
            {
                var go = new GameObject("ITM_SonsTom" + tomI); Object.DontDestroyOnLoad(go);
                f = go.AddComponent<AudioSource>(); f.playOnAwake = false; f.spatialBlend = 0f; tons[tomI] = f;
            }
            tomI = (tomI + 1) % tons.Length;
            f.pitch = pitch; f.volume = ITMAudio.Efeitos; f.PlayOneShot(c, vol);
        }
        static AudioClip chimeMT, frutaC, moedaC, explosaoC, miniExpC;
        public static void MiniTurboNivel(int n)
        {
            var fm = Ficheiro("miniturbo" + Mathf.Clamp(n, 1, 3));   // V2.1s: os 3 sons do tester (um por nível)
            if (fm != null) { Fonte().PlayOneShot(fm, 0.7f); return; }
            if (chimeMT == null) chimeMT = Melodia("mt", new[] { 1046f, 1568f }, new[] { 0.05f, 0.12f }, 0.22f, false);
            Tom(chimeMT, new[] { 1f, 1f, 1.26f, 1.5f }[Mathf.Clamp(n, 0, 3)], 0.8f);
        }
        // fruta: "bloop" sumarento + brilho, cada vez mais agudo com o combo (como no Angry Birds Go)
        public static void Fruta(int combo)
        {
            if (frutaC == null)
            {
                int sr = 44100, n = (int)(sr * 0.22f); var d = new float[n]; double fa = 0, fb = 0;
                for (int i = 0; i < n; i++)
                {
                    float t = (float)i / n;
                    fa += 2 * Mathf.PI * Mathf.Lerp(420f, 980f, Mathf.Sqrt(t)) / sr;
                    fb += 2 * Mathf.PI * 2350f / sr;
                    float env = Mathf.Min(1f, t * 80f) * Mathf.Pow(1f - t, 2f);
                    d[i] = (Mathf.Sin((float)fa) * 0.55f + Mathf.Sin((float)fb) * 0.18f * (1f - t)) * env;
                }
                frutaC = AudioClip.Create("fruta", n, 1, sr, false); frutaC.SetData(d, 0);
            }
            Tom(frutaC, 1f + Mathf.Min(combo, 15) * 0.045f, 0.7f);
        }
        // moeda apanhada na pista: "pop" curtinho e baixo (nada de "ding" de máquina)
        static float ultimaMoeda;
        public static void MoedaApanhada()
        {
            if (Time.unscaledTime - ultimaMoeda < 0.07f) return; ultimaMoeda = Time.unscaledTime;
            if (moedaC == null) moedaC = Bip("moedaPop", 0.06f, 1600f, 2300f, 0.22f, false);
            Tom(moedaC, Random.Range(0.94f, 1.08f), 0.5f);
        }
        // explosões: TNT das A-B (grande) e motor que rebenta / mini-turbo falhado (pequena)
        public static void Explosao(float vol = 1f)
        {
            if (explosaoC == null) explosaoC = Som("explosao", 0.9f, 110f, 30f, 0.85f, 0f, 0f, false, 55f, 0.75f, 300f);
            Fonte().PlayOneShot(explosaoC, vol);
        }
        public static void MiniExplosao()
        {
            if (miniExpC == null) miniExpC = Som("miniexp", 0.35f, 180f, 60f, 0.8f, 0f, 0f, false, 70f, 0.6f, 300f);
            Fonte().PlayOneShot(miniExpC, 0.8f);
        }
        // V2.1s: sons dos OBSTÁCULOS da pista (ficheiros do tester: bola a rolar, objeto a cair, objeto a subir), pela distância
        public static void Obstaculo(string nome, Vector3 pos, float vol = 1f, float raio = 40f)
        {
            float d = PelaDistancia(pos, raio); if (d < 0.03f) return;
            var c = Ficheiro("obstaculo_" + nome); if (c == null) return;
            Fonte().PlayOneShot(c, vol * d);
        }
        // volume pela distância ao jogador: perto ouve-se, a 45 m já não (sons dos outros pilotos e dos obstáculos)
        public static float PelaDistancia(Vector3 pos, float raio = 45f)
        {
            var p = ITMPista.Atual; if (p == null || p.KartJogador == null) return 0f;
            float d = Vector3.Distance(p.KartJogador.transform.position, pos);
            return Mathf.Clamp01(1f - d / raio);
        }

        public static void Passar()
        {
            if (Time.unscaledTime - ultimoPassar < 0.05f) return;
            ultimoPassar = Time.unscaledTime;
            if (passar == null) passar = Bip("passar", 0.05f, 620f, 700f, 0.15f, false);
            Fonte().PlayOneShot(passar);
        }

        public static void Moeda()
        {
            if (moeda == null)
            {
                // o clássico "ding-ding" das moedas
                int sr = 44100, n = (int)(sr * 0.32f);
                var d = new float[n];
                for (int i = 0; i < n; i++)
                {
                    float t = (float)i / sr;
                    float f = t < 0.07f ? 988f : 1319f;
                    float env = t < 0.07f ? 1f : Mathf.Exp(-(t - 0.07f) * 9f);
                    d[i] = Mathf.Sign(Mathf.Sin(2 * Mathf.PI * f * t)) * 0.18f * env;
                }
                moeda = AudioClip.Create("moeda", n, 1, sr, false);
                moeda.SetData(d, 0);
            }
            Fonte().PlayOneShot(moeda);
        }

        public static void Caixa()
        {
            var fc = Ficheiro("caixa_item");   // V2.1s: som do tester
            if (fc != null) { Fonte().PlayOneShot(fc, 0.7f); return; }
            if (caixa == null) caixa = Melodia("caixa", new[] { 1046f, 1318f, 1568f, 2093f }, new[] { 0.04f, 0.04f, 0.04f, 0.16f }, 0.16f, false);   // V2.1r: brilho (era um "salto")
            Fonte().PlayOneShot(caixa);
        }

        // sequência de notas (frequências em Hz, cada uma com a sua duração)
        static AudioClip Melodia(string nome, float[] notas, float[] dur, float vol, bool quadrada)
        {
            int sr = 44100; float totalT = 0; foreach (var x in dur) totalT += x;
            int n = Mathf.CeilToInt(sr * (totalT + 0.3f));
            var d = new float[n];
            int pos = 0;
            for (int k = 0; k < notas.Length; k++)
            {
                int len = Mathf.CeilToInt(sr * dur[k]);
                int cauda = Mathf.Min(n - pos, len + sr / 4);
                for (int i = 0; i < cauda; i++)
                {
                    float t = (float)i / sr;
                    float s = Mathf.Sin(2 * Mathf.PI * notas[k] * t);
                    if (quadrada) s = Mathf.Sign(s) * 0.5f + Mathf.Sin(4 * Mathf.PI * notas[k] * t) * 0.2f;
                    float env = Mathf.Min(1f, t * 60f) * Mathf.Exp(-t * (i < len ? 2.5f : 9f));
                    d[pos + i] += s * env * vol;
                }
                pos += len;
                if (pos >= n) break;
            }
            var c = AudioClip.Create(nome, n, 1, sr, false);
            c.SetData(d, 0);
            return c;
        }

        // vitória: arpejo a subir
        public static void Fanfarra()
        {
            if (fanfarra == null) fanfarra = Melodia("fanfarra", new[] { 523f, 659f, 784f, 1047f, 784f, 1047f }, new[] { 0.12f, 0.12f, 0.12f, 0.3f, 0.12f, 0.6f }, 0.16f, true);
            Fonte().PlayOneShot(fanfarra);
        }

        // 4.º lugar: "trombone triste"
        public static void Triste()
        {
            if (triste == null) triste = Melodia("triste", new[] { 392f, 370f, 349f, 330f }, new[] { 0.35f, 0.35f, 0.35f, 0.9f }, 0.16f, true);
            Fonte().PlayOneShot(triste);
        }

        public static void Compra()
        {
            if (compra == null) compra = Melodia("compra", new[] { 880f, 1175f, 1568f }, new[] { 0.08f, 0.08f, 0.25f }, 0.18f, false);
            Fonte().PlayOneShot(compra);
        }

        public static void Erro()
        {
            if (erro == null) erro = Melodia("erro", new[] { 220f, 175f }, new[] { 0.12f, 0.25f }, 0.15f, true);
            Fonte().PlayOneShot(erro);
        }
    
        // ------------------------------------------------------------ v0.9o SONS DOS PODERES E ITENS (sintetizados)
        // som = tom que desliza de f0 a f1 (onda quadrada ou seno), com vibrato, mais ruído (explosões, vento, lava) e um grave
        static AudioClip Som(string nome, float dur, float f0, float f1, float ruido, float vibHz, float vibAmt, bool quadrada, float grave, float vol, float ataque = 40f)
        {
            int sr = 44100, n = Mathf.CeilToInt(sr * dur);
            var d = new float[n];
            var rng = new System.Random(nome.GetHashCode());
            double fase = 0, faseG = 0; float rf = 0f;
            for (int i = 0; i < n; i++)
            {
                float t = (float)i / n, seg = (float)i / sr;
                float f = Mathf.Lerp(f0, f1, t) * (1f + vibAmt * Mathf.Sin(2f * Mathf.PI * vibHz * seg));
                fase += 2 * Mathf.PI * f / sr;
                float s = Mathf.Sin((float)fase);
                if (quadrada) s = Mathf.Sign(s) * 0.55f;
                float r = (float)(rng.NextDouble() * 2 - 1);
                rf += (r - rf) * 0.25f;                                   // ruído um pouco abafado
                float g = 0f;
                if (grave > 0f) { faseG += 2 * Mathf.PI * Mathf.Lerp(grave, grave * 0.4f, t) / sr; g = Mathf.Sin((float)faseG); }
                float env = Mathf.Min(1f, t * ataque) * Mathf.Pow(1f - t, 1.6f);
                d[i] = (s * (1f - ruido) + rf * ruido * 1.6f + g * 0.7f) * env * vol;
            }
            var c = AudioClip.Create(nome, n, 1, sr, false);
            c.SetData(d, 0);
            return c;
        }

        static readonly System.Collections.Generic.Dictionary<ITMItens.Item, AudioClip> sonsPoder = new System.Collections.Generic.Dictionary<ITMItens.Item, AudioClip>();
        static AudioClip SomDe(ITMItens.Item i)
        {
            AudioClip c;
            if (sonsPoder.TryGetValue(i, out c) && c != null) return c;
            switch (i)
            {
                case ITMItens.Item.Onda: c = Som("p_nota", 1.0f, 1320f, 1320f, 0f, 6f, 0.02f, false, 0f, 0.28f, 30f); break;   // V2.1r: NOTA ALTA (era onda do mar)
                case ITMItens.Item.Bomba: c = Som("p_boom", 0.7f, 120f, 40f, 0.75f, 0f, 0f, false, 70f, 0.55f, 200f); break;
                case ITMItens.Item.Laser: c = Som("p_laser", 0.4f, 1800f, 300f, 0.05f, 30f, 0.05f, true, 0f, 0.3f); break;
                case ITMItens.Item.Voo: c = Som("p_voo", 1.2f, 300f, 900f, 0.7f, 7f, 0.2f, false, 0f, 0.4f, 6f); break;
                case ITMItens.Item.Ippon: c = Som("p_ippon", 0.55f, 170f, 55f, 0.55f, 0f, 0f, false, 50f, 0.65f, 250f); break;   // V2.1r: projeção de judo (baque)
                case ITMItens.Item.Mergulho: c = Som("p_mergulho", 0.75f, 1600f, 380f, 0.15f, 0f, 0f, false, 0f, 0.35f); break;
                case ITMItens.Item.Intangivel: c = Som("p_glitch", 0.55f, 300f, 1400f, 0.2f, 22f, 0.6f, true, 0f, 0.28f); break;
                case ITMItens.Item.BolhaIma: c = Som("p_bolha", 0.55f, 600f, 1250f, 0f, 12f, 0.08f, false, 0f, 0.35f); break;
                case ITMItens.Item.Tornado: c = Som("p_tornado", 1.0f, 200f, 500f, 0.85f, 9f, 0.4f, false, 0f, 0.4f, 8f); break;
                case ITMItens.Item.BolaRolante: c = Som("p_rolo", 0.9f, 90f, 70f, 0.5f, 5f, 0.3f, false, 55f, 0.5f, 10f); break;
                case ITMItens.Item.Orbita: c = Som("p_orbita", 0.6f, 880f, 1320f, 0f, 4f, 0.03f, false, 0f, 0.3f); break;
                case ITMItens.Item.Lava: c = Som("p_lava", 0.9f, 140f, 90f, 0.8f, 0f, 0f, false, 50f, 0.45f, 20f); break;
                case ITMItens.Item.Hipnose: c = Som("p_hipnose", 0.9f, 420f, 380f, 0f, 6f, 0.35f, false, 0f, 0.35f); break;
                case ITMItens.Item.Nuvem: case ITMItens.Item.Trovoada: c = Som("p_trovao", 1.0f, 70f, 30f, 0.9f, 0f, 0f, false, 45f, 0.55f, 120f); break;
                case ITMItens.Item.TempoParado: c = Som("p_tempo", 1.1f, 800f, 110f, 0.05f, 3f, 0.15f, false, 0f, 0.35f); break;
                case ITMItens.Item.Turbo: case ITMItens.Item.TriploTurbo: case ITMItens.Item.Lenda: c = Som("p_turbo", 0.6f, 200f, 700f, 0.55f, 0f, 0f, false, 0f, 0.4f, 12f); break;
                case ITMItens.Item.Escudo: c = Som("p_escudo", 0.45f, 500f, 1000f, 0f, 10f, 0.05f, false, 0f, 0.3f); break;
                case ITMItens.Item.Oleo: c = Som("p_oleo", 0.5f, 320f, 80f, 0.6f, 16f, 0.35f, false, 0f, 0.4f, 90f); break;   // V2.1r: "splash" de líquido a cair
                case ITMItens.Item.Muro: case ITMItens.Item.Fumo: c = Som("p_largar", 0.35f, 220f, 120f, 0.5f, 0f, 0f, false, 80f, 0.4f); break;
                default: c = Som("p_lancar", 0.3f, 500f, 1100f, 0.2f, 0f, 0f, true, 0f, 0.25f); break;
            }
            sonsPoder[i] = c;
            return c;
        }

        // toca o som de um poder ou item (o do jogador alto; o dos outros mais baixo)
        // V2.1r: os ficheiros que não combinavam com o poder (onda do mar na NOTA ALTA, papel no PNG GUY, "abastecer" no
        // ÓLEO, mergulho no IPPON) foram trocados por sons sintetizados; turbo, escudo e tornado mais baixos.
        static readonly System.Collections.Generic.HashSet<ITMItens.Item> semFicheiro = new System.Collections.Generic.HashSet<ITMItens.Item>
            { ITMItens.Item.Onda, ITMItens.Item.Intangivel, ITMItens.Item.Oleo, ITMItens.Item.Ippon };
        static float Ganho(ITMItens.Item i)
        {
            switch (i)
            {
                case ITMItens.Item.Turbo: case ITMItens.Item.TriploTurbo: case ITMItens.Item.Lenda: return 0.6f;
                case ITMItens.Item.Escudo: return 0.5f;
                case ITMItens.Item.Tornado: return 0.6f;
            }
            return 1f;
        }
        // toca o som de um poder ou item: o do jogador alto; o dos outros pela DISTÂNCIA (raio de 45 m)
        public static void Poder(ITMItens.Item i, bool meu) { Poder(i, meu, meu ? 1f : 0.35f); }
        public static void Poder(ITMItens.Item i, bool meu, Vector3 pos) { if (meu) Poder(i, true, 1f); else { float d = PelaDistancia(pos); if (d > 0.02f) Poder(i, false, d); } }
        static void Poder(ITMItens.Item i, bool meu, float perto)
        {
            // V2.1q: a BOLA é um pontapé; V2.1r: com mais peso
            if (i == ITMItens.Item.Bola) { if (pontape == null) pontape = Ruido("pontape", 0.18f, 0.4f, 1.2f, 0.25f); Fonte().PlayOneShot(pontape, meu ? 1f : 0.6f * perto); return; }
            var f = semFicheiro.Contains(i) ? null : Ficheiro("Poderes/" + i.ToString().ToLowerInvariant());
            var c = f != null ? f : SomDe(i);
            Fonte().PlayOneShot(c, (meu ? 0.7f / Efeitos : 0.6f * perto) * Ganho(i));
        }
    }
}
