using UnityEngine;

namespace ITMJogo
{
    // REMAKE (18/12/2026): emotes exclusivos das 5 bases novas (34–38) e das 52 skins novas (39–90).
    // Cada um tem fases com nome (a personagem faz uma pequena "história" de 4 a 5 s) e efeitos próprios em ITMEmoteFXRK.cs.
    public partial class ITMEmote
    {
        public const int PrimeiroRK = 34;

        static readonly string[] NomesRK =
        {
            "O DOUTOR CHEGOU", "BAILE DO LOPEZ", "AURA MÁXIMA", "CHUVA DE MOEDAS", "POEMA DO DIA",              // 34–38
            "BRINDE DE GALA", "JURAMENTO DO ESPECTRO", "GOLAÇO", "MARTELINHO", "BAFO GELADO",                   // 39–43
            "SHIKO", "HORA DO BAMBU", "HO-HO-HORROR", "MONTE DE OSSOS", "PASTÉIS DE NATA",                      // 44–48
            "SACO DE PRENDAS", "QUEIMA DAS FITAS", "SOLO DE GUITARRA", "LUZES DA CIDADE", "ERUPÇÃO GELADA",     // 49–53
            "BRILHO DE DIAMANTE", "COMPRESSÃO", "EM LOOP", "REUNIÃO DE PAIS", "FEITIÇO",                        // 54–58
            "HORTA FRESCA", "MOLHO A ESCORRER", "ABORDAGEM", "HOLE IN ONE", "BRINDE NO MAR",                    // 59–63
            "ONDA PERFEITA", "CUME CONQUISTADO", "JULGAMENTO DE LUZ", "FÚRIA RUBRA", "SAMBA NO PÉ",             // 64–68
            "O GRITO", "POP!", "BAFO DE FOGO", "CHAMA FANTASMA", "MÃOS AO AR",                                  // 69–73
            "BOMBA DE FUMO", "ACABADO DE SAIR", "TESOURO", "SPRAY", "AFUNDANÇO",                                // 74–78
            "DOCES OU TRAVESSURAS", "SALTO NO RALI", "RECEITA MÉDICA", "BRONZEADO", "KICKFLIP",                 // 79–83
            "SERENATA", "POLEGAR IMPERIAL", "AURA SOMBRIA", "TO THE MOON", "PRENDA SURPRESA",                   // 84–88
            "BOLA DE NEVE", "MARCADOR",                                                                         // 89–90
            "SÓ MAIS UM VÍDEO", "TOQUES E GOLO", "FINTA E GOLO", "BRASAS",                                       // 91–94 (24/12)
            "ERRO 404", "SEMPRE IMPECÁVEL", "AURA DA MORTE",                                                     // 95–97
        };

        // fim de cada fase (s); a última é a duração do ciclo
        internal static readonly float[][] FasesRK =
        {
            new[] { 1.4f, 2.6f, 4.2f, 5.0f }, new[] { 2.8f, 4.0f }, new[] { 1.2f, 2.6f, 4.4f, 5.2f }, new[] { 1.0f, 1.6f, 3.6f, 4.4f }, new[] { 2.2f, 3.0f, 4.6f },
            new[] { 1.4f, 2.4f, 3.6f, 4.6f }, new[] { 1.2f, 2.6f, 3.6f, 4.8f }, new[] { 2.2f, 2.8f, 4.6f }, new[] { 0.5f, 1.0f, 1.5f, 2.0f, 3.6f }, new[] { 1.6f, 2.8f, 4.4f },
            new[] { 1.0f, 1.6f, 2.6f, 3.2f, 4.4f }, new[] { 1.5f, 3.0f, 4.6f }, new[] { 2.0f, 2.6f, 4.2f }, new[] { 1.2f, 2.2f, 3.4f, 4.4f }, new[] { 1.2f, 2.8f, 4.0f },
            new[] { 1.6f, 3.0f, 4.6f }, new[] { 1.4f, 2.2f, 4.0f }, new[] { 2.0f, 3.0f, 4.6f }, new[] { 2.4f, 3.6f, 4.8f }, new[] { 1.2f, 2.0f, 3.4f },
            new[] { 1.2f, 2.4f, 3.6f, 4.8f }, new[] { 1.2f, 2.6f, 3.6f }, new[] { 3.0f, 4.0f }, new[] { 1.4f, 2.6f, 3.8f, 4.8f }, new[] { 1.4f, 2.8f, 4.4f },
            new[] { 1.4f, 2.8f, 4.2f }, new[] { 1.6f, 2.8f, 4.2f }, new[] { 1.4f, 2.6f, 4.0f }, new[] { 1.2f, 1.7f, 3.0f, 4.4f }, new[] { 1.6f, 2.6f, 4.2f },
            new[] { 3.0f, 4.2f }, new[] { 1.6f, 2.4f, 4.0f }, new[] { 1.4f, 2.8f, 4.2f }, new[] { 1.2f, 2.2f, 3.4f, 4.4f }, new[] { 3.2f, 4.4f },
            new[] { 1.2f, 3.2f, 4.2f }, new[] { 1.0f, 2.0f, 3.0f, 4.0f }, new[] { 1.2f, 2.8f, 4.0f }, new[] { 1.2f, 2.8f, 4.0f }, new[] { 1.2f, 2.4f, 3.6f, 4.8f },
            new[] { 1.2f, 1.8f, 3.0f, 4.2f }, new[] { 1.6f, 2.8f, 4.0f }, new[] { 1.4f, 2.8f, 4.2f }, new[] { 0.8f, 2.6f, 3.6f }, new[] { 2.0f, 2.6f, 3.2f, 4.4f },
            new[] { 1.4f, 2.6f, 4.2f }, new[] { 2.4f, 3.2f, 4.4f }, new[] { 1.4f, 2.8f, 4.2f }, new[] { 1.6f, 3.0f, 4.4f }, new[] { 1.0f, 1.8f, 2.6f, 3.8f },
            new[] { 2.6f, 3.4f, 4.6f }, new[] { 1.4f, 2.6f, 3.6f, 4.8f }, new[] { 1.4f, 3.0f, 4.4f }, new[] { 1.4f, 2.6f, 4.4f }, new[] { 1.4f, 2.2f, 3.6f, 4.4f },
            new[] { 1.4f, 2.0f, 3.0f, 4.4f }, new[] { 2.0f, 3.0f, 4.4f },
            new[] { 1.4f, 2.6f, 4.4f }, new[] { 2.2f, 2.8f, 4.6f }, new[] { 2.2f, 2.8f, 4.6f }, new[] { 1.2f, 1.8f, 3.0f, 4.2f }, new[] { 3.0f, 4.0f }, new[] { 1.4f, 2.6f, 3.6f, 4.8f }, new[] { 1.4f, 3.0f, 4.4f },   // iguais aos emotes que usam (ComoRK)
        };
        // 24/12: as personagens 91–97 usam os movimentos de emotes que já existem: telemóvel (87), toques na bola (41), fumo (74)
        internal static int ComoRK(int id) { return id == 91 ? 87 : id == 92 || id == 93 ? 41 : id == 94 ? 74 : id == 95 ? 56 : id == 96 ? 85 : id == 97 ? 86 : id; }

        public static int TotalExclusivos { get { return PrimeiroRK + NomesRK.Length; } }

        static string NomeExclusivo(int id)
        {
            if (id < 0) return "?";
            if (id < NomesExclusivos.Length) return NomesExclusivos[id];
            int r = id - PrimeiroRK;
            return r >= 0 && r < NomesRK.Length ? NomesRK[r] : "?";
        }

        // fase atual (índice) e progresso dentro dela (0..1) — também usado pelos efeitos
        internal static int FaseRK(int id, float t, out float u, out float c)
        {
            var f = FasesRK[id - PrimeiroRK];
            c = t % f[f.Length - 1];
            int i = 0; while (i < f.Length - 1 && c >= f[i]) i++;
            float ini = i == 0 ? 0f : f[i - 1];
            u = Mathf.Clamp01((c - ini) / Mathf.Max(0.0001f, f[i] - ini));
            return i;
        }

        static Pose ExclusivoRK(int id, float t)
        {
            var f = FasesRK[id - PrimeiroRK];
            return Fases(t, f, (i, s) =>
            {
                float ini = i == 0 ? 0f : f[i - 1];
                return PoseRK(id, i, Mathf.Clamp01(s / Mathf.Max(0.0001f, f[i] - ini)), t);
            }, 0.22f);
        }

        // ------------------------------------------------------------------ verbos (mexem numa pose)
        const float PI = Mathf.PI;
        static float Sino(float u) { return Mathf.Sin(Mathf.Clamp01(u) * PI); }
        static float Ss(float u) { return Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(u)); }
        static Vector3 V(float x, float y, float z) { return new Vector3(x, y, z); }

        static void Repouso(ref Pose p) { p.bE = V(0, 0, -8); p.bD = V(0, 0, 8); }
        static void Segura(ref Pose p, bool d, float sobe = 0f)
        {
            if (d) { p.bD = V(-30 - sobe, 0, 12); p.aD = V(-80, 0, 0); } else { p.bE = V(-30 - sobe, 0, -12); p.aE = V(-80, 0, 0); }
        }
        static void SeguraDois(ref Pose p, float sobe = 0f) { Segura(ref p, true, sobe); Segura(ref p, false, sobe); p.bD.z = 6; p.bE.z = -6; }
        static void BracoAr(ref Pose p, bool d, float k = 1f)
        {
            if (d) { p.bD = V(0, 0, 150 * k); p.aD = V(0, 0, 12 * k); } else { p.bE = V(0, 0, -150 * k); p.aE = V(0, 0, -12 * k); }
        }
        static void Vitoria(ref Pose p, float k = 1f) { BracoAr(ref p, true, k); BracoAr(ref p, false, k); }
        static void Boca(ref Pose p, bool d)
        {
            if (d) { p.bD = V(-45, 0, 25); p.aD = V(-135, 0, 0); } else { p.bE = V(-45, 0, -25); p.aE = V(-135, 0, 0); }
        }
        static void Apontar(ref Pose p, bool d, float sobe = 0f)
        {
            if (d) { p.bD = V(-85 - sobe, 0, 8); p.aD = Vector3.zero; } else { p.bE = V(-85 - sobe, 0, -8); p.aE = Vector3.zero; }
        }
        static void Atirar(ref Pose p, bool d, float u)
        {
            float k = Ss(u * 1.4f - 0.2f), s = d ? 1f : -1f;
            p.tr = V(-10 + 25 * k, -s * (25 - 50 * k), 0);
            var b = Vector3.Lerp(V(45, 0, 35 * s), V(-150, 0, 10 * s), k); var a = Vector3.Lerp(V(-100, 0, 0), V(-10, 0, 0), k);
            if (d) { p.bD = b; p.aD = a; p.bE = V(-30, 0, -20); } else { p.bE = b; p.aE = a; p.bD = V(-30, 0, 20); }
            p.pD = V(10 * k * s, 0, 0); p.pE = V(-10 * k * s, 0, 0);
        }
        static void Agachar(ref Pose p, float k)
        {
            p.pE = V(-70 * k, 0, -10 * k); p.pD = V(-70 * k, 0, 10 * k); p.cE = p.cD = V(110 * k, 0, 0);
            p.tr.x += 25 * k; p.salto += -0.22f * k;
        }
        static void Saltar(ref Pose p, float u, float alto = 0.35f)
        {
            float s = Sino(u);
            p.salto += alto * s; p.pE = V(-35 * s, 0, -6); p.pD = V(-15 * s, 0, 6); p.cE = V(70 * s, 0, 0); p.cD = V(50 * s, 0, 0);
        }
        static void Venia(ref Pose p, float k)
        {
            p.tr = V(55 * k, 0, 0); p.cab = V(15 * k, 0, 0);
            p.bD = V(-35 * k, 0, 10); p.aD = V(-80 * k, 0, 0); p.bE = V(20 * k, 0, -15); p.aE = V(-40 * k, 0, 0);
        }
        static void Ancas(ref Pose p, float t, float vel = 6f, float k = 1f)
        {
            float s = S(t * vel) * k;
            p.tr += V(0, 10 * s, 6 * s); p.cab += V(0, -6 * s, -5 * s);
            p.pE = V(-12 * Mathf.Max(0f, s), 0, 0); p.pD = V(-12 * Mathf.Max(0f, -s), 0, 0);
            p.cE = V(24 * Mathf.Max(0f, s), 0, 0); p.cD = V(24 * Mathf.Max(0f, -s), 0, 0);
        }
        static void Guitarra(ref Pose p, float t, float vel = 14f)
        {
            p.bE = V(-50, 25, -30); p.aE = V(-60, 0, -20);
            p.bD = V(-20, 0, 20); p.aD = V(-70 + 20 * S(t * vel), 0, 0);
            p.cab = V(15 * Abs(t * 5f), 0, 0);
            p.pE = V(0, 0, -12); p.pD = V(0, 0, 12);
        }
        static void MaosAnca(ref Pose p) { p.bE = V(-20, 0, -40); p.aE = V(-100, 0, 40); p.bD = V(-20, 0, 40); p.aD = V(-100, 0, -40); }
        static void Levitar(ref Pose p, float t, float alto = 0.3f)
        {
            p.salto += alto + 0.04f * S(t * 2.5f);
            p.pE = V(-10, 0, -6); p.pD = V(-10, 0, 6); p.cE = p.cD = V(30, 0, 0);
        }
        static void Gira(ref Pose p, float u, float voltas = 1f) { p.raiz.y += 360f * voltas * Ss(u); }
        static void Bicep(ref Pose p) { p.bE = V(0, 0, -90); p.aE = V(0, 0, -105); p.bD = V(0, 0, 90); p.aD = V(0, 0, 105); }
        static void Tremer(ref Pose p, float t, float k)
        {
            p.tr += V(4 * k * Ruido(t, 19f), 6 * k * Ruido(t, 23f), 4 * k * Ruido(t, 29f));
            p.cab += V(8 * k * Ruido(t, 31f), 10 * k * Ruido(t, 37f), 0);
        }
        static void Garras(ref Pose p) { p.bE = V(-60, 0, -40); p.aE = V(-70, 0, 0); p.bD = V(-60, 0, 40); p.aD = V(-70, 0, 0); }
        static void Passada(ref Pose p, float t, float vel = 7f, float k = 1f)
        {
            float s = S(t * vel) * k;
            p.pE = V(-25 * s, 0, 0); p.pD = V(25 * s, 0, 0); p.cE = V(30 * Mathf.Max(0f, s), 0, 0); p.cD = V(30 * Mathf.Max(0f, -s), 0, 0);
            p.bE = V(25 * s, 0, -8); p.bD = V(-25 * s, 0, 8); p.salto += 0.02f * Mathf.Abs(s);
        }

        // ------------------------------------------------------------------ os 57 emotes
        static Pose PoseRK(int id, int i, float u, float t)
        {
            var p = new Pose();
            Repouso(ref p); id = ComoRK(id);
            switch (id)
            {
                case 34: // O DOUTOR CHEGOU: entra a gingar, ajeita o fio, cruza os braços e aponta para ti
                    if (i == 0) { Passada(ref p, t, 6f, 0.8f); p.cab = V(-8, 10 * S(t * 3f), 0); p.tr.y = 8 * S(t * 3f); }
                    else if (i == 1) { p.bE = V(-35, 0, 20); p.aE = V(-115, 0, 20); p.bD = V(-35, 0, -20); p.aD = V(-115, 0, -20); p.cab = V(-14, 0, 0); p.tr.x = -6; }
                    else if (i == 2) { BracosCruzados(ref p); p.cab = V(10 * Abs(t * 3f), 15, 6); p.tr.x = -5; }
                    else { Apontar(ref p, true); p.cab = V(0, -6, -10); p.tr.y = -12; }
                    break;
                case 35: // BAILE DO LOPEZ: salsa com maracas e rodopio
                    if (i == 0)
                    {
                        float s = S(t * 7f);
                        p.bE = V(-20, 0, -95); p.aE = V(0, 0, -60 - 25 * Abs(t * 14f)); p.bD = V(-20, 0, 95); p.aD = V(0, 0, 60 + 25 * Abs(t * 14f + 1f));
                        p.pE = V(-25 * Mathf.Max(0f, s), 0, 0); p.pD = V(25 * Mathf.Max(0f, -s), 0, 0); p.cE = V(30 * Mathf.Max(0f, s), 0, 0);
                        p.tr = V(0, 12 * s, 6 * s); p.raiz = V(0, 0, -5 * s); p.cab = V(0, -10 * s, 0);
                    }
                    else { Vitoria(ref p, 0.9f); Gira(ref p, u, 2f); p.salto = 0.05f * Sino(u); }
                    break;
                case 36: // AURA MÁXIMA: concentra-se, levita, passa a mão pelo cabelo e aterra de braços cruzados
                    if (i == 0) { p.bE = V(0, 0, -22); p.aE = V(-35, 0, 0); p.bD = V(0, 0, 22); p.aD = V(-35, 0, 0); p.cab = V(25, 0, 0); Agachar(ref p, 0.3f); Tremer(ref p, t, u); }
                    else if (i == 1) { Levitar(ref p, t, 0.35f * Ss(u)); p.bE = V(-10, 0, -70); p.aE = V(0, 0, -20); p.bD = V(-10, 0, 70); p.aD = V(0, 0, 20); p.cab = V(-20, 0, 0); }
                    else if (i == 2) { Levitar(ref p, t, 0.35f); p.bD = V(-40, 0, 60); p.aD = V(-140, 0, 0); p.bE = V(-10, 0, -50); p.cab = V(-12, 30 * S(u * PI), 15 * S(u * PI)); p.tr.y = 10 * S(u * PI); }
                    else { BracosCruzados(ref p); p.cab = V(-8, -15, 8); p.salto = 0.35f * (1f - Ss(u * 2.5f)); }
                    break;
                case 37: // CHUVA DE MOEDAS
                    if (i == 0) { p.bD = V(10, 0, 12); p.aD = V(-40, 0, 0); p.cab = V(18, 0, 0); p.tr.y = -10; }
                    else if (i == 1) { Atirar(ref p, true, u); p.bE = Vector3.Lerp(V(-30, 0, -20), V(0, 0, -150), Ss(u)); }
                    else if (i == 2) { Vitoria(ref p, 0.75f + 0.1f * S(t * 8f)); p.cab = V(-30, 0, 0); p.salto = 0.08f * Abs(t * 6f); }
                    else { Boca(ref p, true); p.cab = V(-5, -10, 8); }
                    break;
                case 38: // POEMA DO DIA: lê, aperta o livro ao peito e faz o sinal da paz
                    if (i == 0) { SeguraDois(ref p, 5); p.cab = V(22, 8 * S(t * 1.2f), 0); p.tr = V(6, 0, 4 * S(t * 1.5f)); }
                    else if (i == 1) { p.bE = V(-30, 0, 25); p.aE = V(-120, 0, 30); p.bD = V(-30, 0, -25); p.aD = V(-120, 0, -30); p.cab = V(0, 0, 14); p.tr.z = 6; }
                    else { p.bD = V(-40, 0, 65); p.aD = V(-135, 0, 0); p.bE = V(0, 0, -20); p.cab = V(0, 0, -12); p.tr.z = -10; Saltar(ref p, u * 2f % 1f, 0.06f); }
                    break;
                case 39: // BRINDE DE GALA
                    if (i == 0) { Segura(ref p, true); p.bE = V(30, 0, -10); p.aE = V(-90, 0, 0); p.cab = V(-6, 0, 0); }
                    else if (i == 1) { p.bD = V(-150, 0, 10); p.aD = V(-20, 0, 0); p.bE = V(30, 0, -10); p.aE = V(-90, 0, 0); p.cab = V(-15, 0, 0); }
                    else if (i == 2) { Boca(ref p, true); p.cab = V(-25, 0, 0); p.bE = V(30, 0, -10); p.aE = V(-90, 0, 0); }
                    else { Venia(ref p, Sino(u)); }
                    break;
                case 40: // JURAMENTO DO ESPECTRO: punho ao peito, ajoelha, ergue o punho e abre os braços
                    if (i == 0) { p.bD = V(-40, 0, 30); p.aD = V(-125, 0, 0); p.cab = V(20, 0, 0); }
                    else if (i == 1) { p.bD = V(-40, 0, 30); p.aD = V(-125, 0, 0); p.pE = V(-80, 0, 0); p.cE = V(85, 0, 0); p.pD = V(10, 0, 0); p.cD = V(100, 0, 0); p.salto = -0.38f; p.cab = V(25, 0, 0); p.tr.x = 10; }
                    else if (i == 2) { BracoAr(ref p, true); p.aD = V(0, 0, 25); p.cab = V(-20, 0, 0); }
                    else { p.bE = V(-5, 0, -110); p.bD = V(-5, 0, 110); p.cab = V(-25, 0, 0); p.tr.x = -10; p.salto = 0.05f * Sino(u); }
                    break;
                case 41: // GOLAÇO: toques de joelho, remate e joelhada de festejo
                    if (i == 0)
                    {
                        float s = S(t * 9f);
                        p.pE = V(-45 * Mathf.Max(0f, s), 0, 0); p.cE = V(50 * Mathf.Max(0f, s), 0, 0);
                        p.pD = V(-45 * Mathf.Max(0f, -s), 0, 0); p.cD = V(50 * Mathf.Max(0f, -s), 0, 0);
                        p.bE = V(0, 0, -45); p.bD = V(0, 0, 45); p.cab = V(25, 0, 0);
                    }
                    else if (i == 1) { float k = Ss(u * 1.5f); p.pD = V(Mathf.Lerp(40, -85, k), 0, 0); p.cD = V(Mathf.Lerp(90, 0, k), 0, 0); p.bE = V(-40, 0, -50); p.bD = V(20, 0, 40); p.tr.x = -10 * k; }
                    else { p.pE = p.pD = V(10, 0, 0); p.cE = p.cD = V(100, 0, 0); p.salto = -0.42f; p.desloc = V(0, 0, 0.5f * Ss(u * 2f)); p.tr.x = -25; p.cab = V(-30, 0, 0); p.bE = V(-10, 0, -120); p.bD = V(-10, 0, 120); }
                    break;
                case 42: // MARTELINHO de São João: quatro marteladas e dança de arraial
                    if (i < 4) { float k = Sino(u); p.bD = V(Mathf.Lerp(-155, -60, k), 0, 12); p.aD = V(-40 * k, 0, 0); p.tr = V(18 * k, i % 2 == 0 ? 10 : -10, 0); p.cab = V(-10 + 15 * k, 0, 0); p.salto = 0.05f * (1f - k); }
                    else { Ancas(ref p, t, 8f); p.bE = V(0, 0, -120 + 25 * S(t * 8f)); p.bD = V(0, 0, 120 + 25 * S(t * 8f)); p.salto += 0.05f * Abs(t * 8f); }
                    break;
                case 43: // BAFO GELADO
                    if (i == 0) { BracosCruzados(ref p); Tremer(ref p, t * 3f, 1.4f); Agachar(ref p, 0.15f); }
                    else if (i == 1) { p.bE = V(-50, 0, -12); p.aE = V(-130, 0, 10 * S(t * 20f)); p.bD = V(-50, 0, 12); p.aD = V(-130, 0, -10 * S(t * 20f)); p.cab = V(8, 0, 0); }
                    else { Apontar(ref p, true, 10); Apontar(ref p, false, 10); p.bD.z = 15; p.bE.z = -15; p.tr.x = 12; p.cab = V(-5, 0, 0); }
                    break;
                case 44: // SHIKO (sumo): sal ao ar, posição, perna ao lado e PISADA
                    if (i == 0) { Atirar(ref p, true, u); p.cab = V(-20, 0, 0); }
                    else if (i == 1 || i == 3) { Agachar(ref p, 0.55f); p.pE.z = -35; p.pD.z = 35; p.bE = V(-25, 0, -20); p.aE = V(-30, 0, 0); p.bD = V(-25, 0, 20); p.aD = V(-30, 0, 0); if (i == 3) p.salto -= 0.06f * Sino(u * 3f); }
                    else if (i == 2) { float k = Sino(u); p.pE = V(0, 0, -80 * k); p.cE = V(15, 0, 0); p.pD = V(-20, 0, 20); p.cD = V(30, 0, 0); p.tr = V(10, 0, 18 * k); p.bD = V(-20, 0, 30); p.bE = V(0, 0, -70 * k); }
                    else { p.bE = V(-80, 0, 5 * Sino(u * 2f)); p.bD = V(-80, 0, -5 * Sino(u * 2f)); p.cab = V(20 * Sino(u), 0, 0); Agachar(ref p, 0.2f); }
                    break;
                case 45: // HORA DO BAMBU (panda sentado)
                    p.salto = -0.42f; p.pE = V(-85, 0, -15); p.pD = V(-85, 0, 15); p.cE = p.cD = V(5, 0, 0);
                    if (i == 0) { Boca(ref p, true); p.aD.x = -125 - 10 * Abs(t * 6f); p.cab = V(5 * Abs(t * 6f), 0, 0); p.bE = V(-30, 0, -30); }
                    else if (i == 1) { p.tr = V(-35 * Sino(u), 0, 0); p.pE.x = p.pD.x = -110 * Sino(u) - 85 * (1f - Sino(u)); p.bE = V(-60, 0, -40); p.bD = V(-60, 0, 40); p.cab = V(-10, 0, 0); }
                    else { BracoAr(ref p, true); p.aD = V(0, 0, 25 * S(t * 7f)); p.tr.z = 8 * S(t * 4f); p.cab = V(0, 0, 10 * S(t * 4f)); }
                    break;
                case 46: // HO-HO-HORROR: sininho aos solavancos, cabeça a rodar devagar e salto para a frente
                    if (i == 0) { BracoAr(ref p, true, 0.8f); p.aD = V(0, 0, 30 * Mathf.Sign(S(t * 18f))); int q = Mathf.FloorToInt(t * 8f); p.cab = V(15 * Ruido(q, 1), 25 * Ruido(q, 2), 20 * Ruido(q, 3)); }
                    else if (i == 1) { p.cab = V(0, 95 * Ss(u), 10); p.bD = V(0, 0, 8); }
                    else { float susto = Sino(Mathf.Clamp01((u - 0.3f) / 0.5f)); p.bE = V(-100 - 40 * susto, 0, -30); p.bD = V(-100 - 40 * susto, 0, 30); p.aE = p.aD = V(-40, 0, 0); p.tr = V(10 + 25 * susto, 0, 0); p.desloc = V(0, 0, 0.35f * susto); p.salto = 0.1f * susto; Tremer(ref p, t, 1f - susto); }
                    break;
                case 47: // MONTE DE OSSOS: ruge, desaba num monte, treme e monta-se outra vez
                    if (i == 0) { Garras(ref p); p.tr.x = -15; p.cab = V(-30, 0, 0); }
                    else if (i == 1) { float k = Ss(u * 1.6f); p.salto = -0.6f * k; p.bE = V(-20, 0, -100 * k); p.bD = V(-20, 0, 100 * k); p.pE = V(-60 * k, 0, -50 * k); p.pD = V(-60 * k, 0, 50 * k); p.raiz = V(25 * k, 0, 15 * k); p.cab = V(40 * k, 0, 30 * k); }
                    else if (i == 2) { p.salto = -0.6f; p.bE = V(-20, 0, -100); p.bD = V(-20, 0, 100); p.pE = V(-60, 0, -50); p.pD = V(-60, 0, 50); p.raiz = V(25 + 4 * Ruido(t, 30f), 0, 15); p.cab = V(40, 0, 30); }
                    else { Vitoria(ref p, Ss(u * 2f)); Saltar(ref p, u, 0.25f); }
                    break;
                case 48: // PASTÉIS DE NATA
                    if (i == 0) { SeguraDois(ref p, 10); p.cab = V(10 * Abs(t * 3f), 0, 0); p.tr.x = -5; }
                    else if (i == 1) { Segura(ref p, false, 10); Atirar(ref p, true, (u * 3f) % 1f); Segura(ref p, false, 10); }
                    else { Segura(ref p, false, 10); if (u < 0.55f) { p.bD = V(-60, 0, 0); p.aD = V(-60, 0, 15 * S(t * 25f)); } else { Boca(ref p, true); p.aD.x = -135 + 90 * Ss((u - 0.75f) * 4f); } p.cab = V(-8, 0, 0); }
                    break;
                case 49: // SACO DE PRENDAS
                    if (i == 0) { p.bD = V(-20, 0, 60); p.aD = V(-150, 0, 0); Passada(ref p, t, 5f, 0.6f); p.bD = V(-20, 0, 60); p.tr.y = 10 * S(t * 5f); Tremer(ref p, t * 2f, 0.4f); }
                    else if (i == 1) { Atirar(ref p, true, (u * 2f) % 1f); }
                    else { p.bE = V(-30, 0, -25); p.aE = V(-90, 0, 0); p.bD = V(-30, 0, 25); p.aD = V(-90, 0, 0); p.tr.x = -15; p.cab = V(-25, 0, 0); p.salto = 0.03f * Abs(t * 10f); }
                    break;
                case 50: // QUEIMA DAS FITAS
                    if (i == 0) { BracoAr(ref p, true); p.bD.z = 140 + 15 * S(t * 7f); p.cab = V(-10, 0, 0); Ancas(ref p, t, 5f, 0.6f); }
                    else if (i == 1) { Atirar(ref p, true, u); p.cab = V(-30 * Ss(u), 0, 0); }
                    else { Vitoria(ref p); p.cab = V(-25, 0, 0); Saltar(ref p, (u * 3f) % 1f, 0.22f); }
                    break;
                case 51: // SOLO DE GUITARRA
                    if (i == 0) { Guitarra(ref p, t); }
                    else if (i == 1) { Guitarra(ref p, t, 22f); p.pE = p.pD = V(10, 0, 0); p.cE = p.cD = V(100, 0, 0); p.salto = -0.4f; p.tr.x = -35; p.cab = V(-30, 0, 0); p.desloc = V(0, 0, 0.4f * Ss(u)); }
                    else { Guitarra(ref p, t, 30f); p.desloc = V(0, 0, 0.4f * (1f - Ss(u * 3f))); Saltar(ref p, (u * 2f) % 1f, 0.2f); p.cab = V(-25, 0, 0); }
                    break;
                case 52: // LUZES DA CIDADE: dança lenta a estalar os dedos, desliza para trás, óculos escuros e pose
                    if (i == 0) { float s = S(t * 3.2f); p.bE = V(-15, 0, -30); p.aE = V(-90, 0, -10 * Abs(t * 3.2f)); p.bD = V(-15, 0, 30); p.aD = V(-90, 0, 10 * Abs(t * 3.2f + 1.6f)); p.tr = V(0, 14 * s, 4 * s); p.cab = V(5, -10 * s, 0); Ancas(ref p, t, 3.2f, 0.7f); }
                    else if (i == 1) { p.bD = V(-40, 0, -10); p.aD = V(-120, 0, 0); p.desloc = V(0, 0, -0.5f * Ss(u)); float s = S(u * 6f * PI); p.pE = V(0, 0, 0); p.cE = V(40 * Mathf.Max(0f, s), 0, 0); p.cD = V(40 * Mathf.Max(0f, -s), 0, 0); }
                    else { p.desloc = V(0, 0, -0.5f * (1f - Ss(u * 2f))); if (u < 0.45f) { Boca(ref p, true); p.aD.x = -150; p.bD.x = -70; } else { Apontar(ref p, true, 60); } p.cab = V(-12, -10, 0); p.tr.y = -10; }
                    break;
                case 53: // ERUPÇÃO GELADA
                    if (i == 0) { Agachar(ref p, 0.6f * Ss(u)); p.bE = V(-40, 0, -15); p.bD = V(-40, 0, 15); p.cab = V(15, 0, 0); Tremer(ref p, t, u); }
                    else if (i == 1) { float k = Sino(u); Agachar(ref p, 0.6f * (1f - k) + 0.3f); p.bE = V(-80 + 70 * k, 0, -10); p.bD = V(-80 + 70 * k, 0, 10); p.salto += 0.25f * k; }
                    else { Vitoria(ref p, Ss(u * 3f)); p.cab = V(-25, 0, 0); p.tr.x = -10; }
                    break;
                case 54: // BRILHO DE DIAMANTE
                    if (i == 0) { Bicep(ref p); p.cab = V(-8, 0, 0); p.tr.x = -6; }
                    else if (i == 1) { p.raiz = V(0, 70 * Sino(u), 0); p.bD = V(0, 0, 90); p.aD = V(0, 0, 105); p.bE = V(-40, 0, -20); p.aE = V(-100, 0, 0); }
                    else if (i == 2) { p.bD = V(-50, 0, -35); p.aD = V(-100, 0, -30 + 15 * S(t * 18f)); p.cab = V(10, -25, 0); }
                    else { MaosAnca(ref p); p.cab = V(-12, 0, 0); p.tr.x = -8; }
                    break;
                case 55: // COMPRESSÃO (.JPG): acena, fica cheio de artefactos aos solavancos e volta ao normal
                    if (i == 0) { BracoAr(ref p, true); p.aD = V(0, 0, 20 + 30 * S(t * 9f)); }
                    else if (i == 1) { int q = Mathf.FloorToInt(t * 7f); p.tr = V(20 * Ruido(q, 1), 25 * Ruido(q, 2), 15 * Ruido(q, 3)); p.cab = V(30 * Ruido(q, 4), 40 * Ruido(q, 5), 0); p.bD = V(60 * Ruido(q, 6), 0, 90 + 50 * Ruido(q, 7)); p.bE = V(60 * Ruido(q, 8), 0, -90 + 50 * Ruido(q, 9)); p.desloc = V(0.06f * Ruido(q, 10), 0, 0); }
                    else { p.bD = V(-60, 0, 20); p.aD = V(0, 0, 90 * Ss(u * 3f)); p.cab = V(0, 0, -8); }
                    break;
                case 56: // EM LOOP (.GIF): o mesmo meio segundo a repetir aos "fotogramas", depois o círculo de carregar
                    if (i == 0) { float q = Mathf.Floor((t % 0.6f) * 10f) / 10f; float s = S(q / 0.6f * 2f * PI); p.bD = V(0, 0, 100 + 50 * s); p.bE = V(0, 0, -100 + 50 * s); p.tr = V(0, 0, 12 * s); p.salto = 0.06f * Mathf.Abs(s); }
                    else { p.bD = V(0, 0, 100); p.bE = V(0, 0, -100); p.cab = V(-10, 0, 0); }
                    break;
                case 57: // REUNIÃO DE PAIS
                    if (i == 0) { p.bE = V(-80, 0, -5); p.aE = V(-90, 0, 0); p.bD = V(-55, 0, 5); p.aD = V(-95 + 10 * S(t * 14f), 0, 0); p.cab = V(20, 0, 0); }
                    else if (i == 1) { Apontar(ref p, true, 25); p.aD = V(0, 0, 18 * S(t * 12f)); p.bE = V(-20, 0, -40); p.aE = V(-100, 0, 40); p.cab = V(-5, 0, -8); }
                    else if (i == 2) { BracosCruzados(ref p); p.pD = V(-15 * Abs(t * 8f), 0, 6); p.cab = V(5, 0, 10); }
                    else { Vitoria(ref p, Ss(u * 3f) * 0.8f); p.cab = V(-20, 0, 0); }
                    break;
                case 58: // FEITIÇO
                    if (i == 0) { float a = t * 5f; p.bD = V(-55 + 15 * Mathf.Sin(a), 0, 20 + 15 * Mathf.Cos(a)); p.aD = V(-40, 0, 0); p.tr.x = 18; p.cab = V(25, 0, 0); p.bE = V(-30, 0, -40); }
                    else if (i == 1) { BracoAr(ref p, true); p.aD = V(0, 0, 25 * S(t * 10f)); p.bE = V(-10, 0, -70); p.cab = V(-20, 0, 0); }
                    else { Levitar(ref p, t, 0.3f); Gira(ref p, u); p.bE = V(-5, 0, -100); p.bD = V(-5, 0, 100); Tremer(ref p, t * 2f, 0.6f); p.cab.x -= 20; }
                    break;
                case 59: // HORTA FRESCA
                    if (i == 0) { p.bE = V(-25, 0, -20); p.aE = V(-90, 0, 0); p.bD = V(-25, 0, 20); p.aD = V(-90 + 15 * S(t * 10f), 0, 0); p.cab = V(-10, 0, 10); }
                    else if (i == 1) { float k = Ss(u * 2f); p.bE = Vector3.Lerp(V(-30, 0, -20), V(0, 0, -150), k); p.bD = Vector3.Lerp(V(-30, 0, 20), V(0, 0, 150), k); Saltar(ref p, u, 0.2f); }
                    else { Ancas(ref p, t, 7f); p.bE = V(0, 0, -130 + 20 * S(t * 7f)); p.bD = V(0, 0, 130 + 20 * S(t * 7f)); }
                    break;
                case 60: // MOLHO A ESCORRER
                    if (i == 0) { float w = S(t * 16f) * (1f - u * 0.5f); p.tr = V(8 * w, 0, 14 * w); p.cab = V(0, 0, -16 * w); p.bE = V(0, 0, -50 - 20 * w); p.bD = V(0, 0, 50 - 20 * w); }
                    else if (i == 1) { if (u < 0.5f) Agachar(ref p, Ss(u * 2f) * 0.6f); else { Vitoria(ref p, 0.8f); Saltar(ref p, (u - 0.5f) * 2f, 0.35f); } }
                    else { Gira(ref p, u, 2f); p.bE = V(0, 0, -80); p.bD = V(0, 0, 80); }
                    break;
                case 61: // ABORDAGEM
                    if (i == 0) { p.bD = V(-75, 0, 20); p.aD = V(-115, 0, 0); p.bE = V(-20, 0, -40); p.aE = V(-100, 0, 40); p.cab = V(-5, 15 * S(t * 1.5f), 0); }
                    else if (i == 1) { Apontar(ref p, true, -10); p.pD = V(-45, 0, 0); p.cD = V(45, 0, 0); p.pE = V(25, 0, 0); p.tr = V(15, -20, 0); p.desloc = V(0, 0, 0.15f * Sino(u * 2f)); p.bE = V(0, 0, -80); }
                    else { BracoAr(ref p, true); p.bE = V(-40, 0, -50); p.aE = V(-80, 0, 0); p.cab = V(-25, 0, 0); Saltar(ref p, u, 0.12f); }
                    break;
                case 62: // HOLE IN ONE
                    if (i == 0) { p.bE = V(-25, 0, 5); p.aE = V(-15, 0, 0); p.bD = V(-25, 0, -5); p.aD = V(-15, 0, 0); p.tr = V(28, 0, 0); p.cab = V(20, 0, 0); p.pE.z = -12; p.pD.z = 12; p.raiz = V(0, 4 * S(t * 6f), 0); }
                    else if (i == 1) { float k = Ss(u); p.tr = V(25, -60 * k, 0); p.bE = V(-25 - 80 * k, 0, 5 + 30 * k); p.bD = V(-25 - 90 * k, 0, -5 + 20 * k); p.aE = p.aD = V(-15 - 40 * k, 0, 0); p.cab = V(20, 40 * k, 0); p.pE.z = -12; p.pD.z = 12; }
                    else if (i == 2) { float k = Ss(u * 2.5f); p.tr = V(Mathf.Lerp(25, -5, k), Mathf.Lerp(-60, 75, k), 0); p.bE = V(Mathf.Lerp(-105, -130, k), 0, Mathf.Lerp(35, -30, k)); p.bD = V(Mathf.Lerp(-115, -140, k), 0, Mathf.Lerp(15, -40, k)); p.aE = p.aD = V(-40, 0, 0); p.cab = V(Mathf.Lerp(20, -10, k), Mathf.Lerp(40, 60, k), 0); p.pD = V(0, 0, 12); p.cD = V(25 * k, 0, 0); }
                    else { BracoAr(ref p, true); p.aD = V(0, 0, 40 * Abs(t * 8f)); Saltar(ref p, u, 0.25f); p.cab = V(-15, 0, 0); }
                    break;
                case 63: // BRINDE NO MAR
                    if (i == 0) { p.bE = V(-10, 0, -140); p.aE = V(0, 0, -115); Segura(ref p, true); p.tr.x = -14; p.raiz = V(0, 0, 5 * S(t * 1.6f)); p.cab = V(-12, 0, 0); }
                    else if (i == 1) { p.bD = V(-60 + 30 * S(t * 26f), 0, 15); p.aD = V(-60, 0, 0); p.cab = V(5, 0, 0); }
                    else { Apontar(ref p, true, 35); p.bE = V(0, 0, -110); p.tr.x = -10; p.cab = V(-20, 0, 0); }
                    break;
                case 64: // ONDA PERFEITA
                    if (i == 0) { float s = S(t * 2.2f); p.raiz = V(0, 80, 6 * s); p.pE = V(-15, 0, -25); p.pD = V(15, 0, 25); p.cE = p.cD = V(45, 0, 0); p.salto = -0.12f + 0.12f * s; p.bE = V(-10, 0, -80 + 15 * S(t * 3f)); p.bD = V(-10, 0, 80 + 15 * S(t * 3f)); p.tr = V(15, 0, -8 * s); p.cab = V(-5, -60, 0); }
                    else { p.bD = V(-10, 0, 80); p.aD = V(0, 0, 60 + 20 * S(t * 16f)); Saltar(ref p, u, 0.2f); p.raiz = V(0, 80 * (1f - Ss(u * 2f)), 0); }
                    break;
                case 65: // CUME CONQUISTADO
                    if (i == 0) { float s = S(t * 5f); p.bE = V(0, 0, -150 * Mathf.Max(0.3f, s)); p.bD = V(0, 0, 150 * Mathf.Max(0.3f, -s)); p.pE = V(-50 * Mathf.Max(0f, -s), 0, 0); p.cE = V(60 * Mathf.Max(0f, -s), 0, 0); p.pD = V(-50 * Mathf.Max(0f, s), 0, 0); p.cD = V(60 * Mathf.Max(0f, s), 0, 0); p.tr.x = 10; p.cab = V(-25, 0, 0); }
                    else if (i == 1) { float k = Ss(u * 1.5f); p.bD = V(Mathf.Lerp(-170, -70, k), 0, 10); p.bE = V(Mathf.Lerp(-170, -70, k), 0, -10); p.aD = p.aE = V(-20, 0, 0); p.tr.x = 20 * k; }
                    else { if (u < 0.5f) { p.bD = V(-60, 0, 75); p.aD = V(-120, 0, 0); } else Vitoria(ref p); p.cab = V(-15, 0, 0); }
                    break;
                case 66: // JULGAMENTO DE LUZ
                    if (i == 0) { Levitar(ref p, t, 0.4f * Ss(u)); p.bE = V(-10, 0, -60 * Ss(u)); p.bD = V(-10, 0, 60 * Ss(u)); p.cab = V(-10, 0, 0); }
                    else if (i == 1) { Levitar(ref p, t, 0.4f); p.bE = V(-16, 0, -124); p.bD = V(-16, 0, 124); p.aE = V(0, 0, -6); p.aD = V(0, 0, 6); p.cab = V(-22, 0, 0); }   // 22/12: as mãos entravam na cabeça
                    else { Levitar(ref p, t, 0.4f * (1f - Ss(u * 1.5f))); p.bE = V(-10, 0, -95); p.bD = V(-10, 0, 95); p.tr.x = -15 * Sino(u * 1.5f); }
                    break;
                case 67: // FÚRIA RUBRA
                    if (i == 0) { Garras(ref p); p.tr.x = 30; p.cab = V(10, 0, 0); Tremer(ref p, t, 1f); Agachar(ref p, 0.2f); }
                    else if (i == 1) { p.tr.x = -20; p.bE = V(-10, 0, -110); p.bD = V(-10, 0, 110); p.aE = V(0, 0, -40); p.aD = V(0, 0, 40); p.cab = V(-35, 0, 0); Tremer(ref p, t * 2f, 0.6f); }
                    else if (i == 2) { float k = Ss(u * 2f); Agachar(ref p, 0.6f * k); p.bD = V(Mathf.Lerp(-150, -40, k), 0, 10); p.aD = V(0, 0, 0); p.cab = V(20 * k, 0, 0); }
                    else { p.bE = V(-30, 0, -50); p.aE = V(-60, 0, 0); p.bD = V(-30, 0, 50); p.aD = V(-60, 0, 0); p.cab = V(-10, 0, 0); p.tr.x = 10; }
                    break;
                case 68: // SAMBA NO PÉ
                    if (i == 0)
                    {
                        float s = S(t * 14f);
                        p.pE = V(-20 * Mathf.Max(0f, s), 0, -6); p.pD = V(-20 * Mathf.Max(0f, -s), 0, 6); p.cE = V(35 * Mathf.Max(0f, s), 0, 0); p.cD = V(35 * Mathf.Max(0f, -s), 0, 0);
                        p.tr = V(-6, 10 * S(t * 7f), 8 * s); p.raiz = V(0, 15 * S(t * 3.5f), 0);
                        p.bE = V(-10, 0, -60 - 50 * Pos(t * 3.5f)); p.bD = V(-10, 0, 60 + 50 * Pos(t * 3.5f + PI)); p.aE = V(0, 0, -30); p.aD = V(0, 0, 30);
                    }
                    else { Vitoria(ref p, 0.9f); Gira(ref p, u, 1.5f); p.salto = 0.04f * Abs(t * 14f); }
                    break;
                case 69: // O GRITO
                    if (i == 0) { p.cab = V(0, 0, 10 * S(t * 2f)); }
                    else { p.bE = V(-40, 0, -40); p.aE = V(-145, 0, 0); p.bD = V(-40, 0, 40); p.aD = V(-145, 0, 0); float w = S(t * 3f); p.tr = V(0, 0, 18 * w); p.raiz = V(0, 0, -8 * w); p.cab = V(-5, 0, -14 * w); p.desloc = V(0.05f * w, 0, 0); }
                    if (i == 2) { p.bE = V(0, 0, -40); p.aE = V(0, 0, -60); p.bD = V(0, 0, 40); p.aD = V(0, 0, 60); p.cab = V(0, 0, 15); p.tr = Vector3.zero; p.raiz = Vector3.zero; p.desloc = Vector3.zero; }
                    break;
                case 70: // POP! — quatro vinhetas de banda desenhada
                    if (i == 0) { p.bD = V(-45, 0, 30); p.aD = V(-130, 0, 0); p.cab = V(10, 0, -15); p.tr.z = 8; }
                    else if (i == 1) { p.bD = V(-40, 0, 65); p.aD = V(-135, 0, 0); p.cab = V(0, 0, 12); p.tr.z = -10; MaosAnca(ref p); p.bD = V(-40, 0, 65); p.aD = V(-135, 0, 0); }
                    else if (i == 2) { Vitoria(ref p, 0.7f); p.aE = V(0, 0, -50); p.aD = V(0, 0, 50); p.cab = V(-15, 0, 0); p.salto = 0.08f; }
                    else { Apontar(ref p, true, 20); p.tr.y = -15; p.cab = V(0, -10, -8); }
                    break;
                case 71: // BAFO DE FOGO
                case 72: // CHAMA FANTASMA
                    if (i == 0) { p.tr.x = -22 * Ss(u); p.cab = V(-25 * Ss(u), 0, 0); p.bE = V(-10, 0, -80); p.bD = V(-10, 0, 80); }
                    else if (i == 1) { p.tr.x = 20; p.cab = V(10, 35 * S(u * 2f * PI), 0); p.bE = V(-30, 0, -40); p.bD = V(-30, 0, 40); Agachar(ref p, 0.15f); }
                    else if (id == 71) { float f = S(t * 9f); p.bE = V(-10, 0, -90 - 30 * f); p.bD = V(-10, 0, 90 + 30 * f); p.salto = 0.15f + 0.08f * f; p.cab = V(-15, 0, 0); }
                    else { p.cab = V(-10 + 18 * Abs(t * 16f), 12 * Ruido(t, 20f), 0); p.bE = V(-30, 0, -50); p.bD = V(-30, 0, 50); Tremer(ref p, t, 0.8f); }
                    break;
                case 73: // MÃOS AO AR (Gavião Polícia)
                    if (i == 0) { Boca(ref p, true); p.tr.x = -6 + 4 * S(t * 12f); p.cab = V(-12, 0, 0); }
                    else if (i == 1) { Apontar(ref p, false, 20); p.aE = V(0, 0, -60); p.bD = V(-20, 0, 40); p.aD = V(-100, 0, -40); p.cab = V(-5, 0, 0); }
                    else if (i == 2) { bool lado = u < 0.5f; p.bD = lado ? V(-10, 0, 95) : V(-85, 0, 8); p.aD = Vector3.zero; p.bE = V(-10, 0, -20); p.cab = V(0, lado ? 50 : 0, 0); p.tr.y = lado ? 20 : 0; }
                    else { BracosCruzados(ref p); p.cab = V(10 * Abs(t * 3f), 0, 0); }
                    break;
                case 74: // BOMBA DE FUMO: posição ninja, bomba ao chão, aparece ao lado e atira uma shuriken
                    if (i == 0) { p.bE = V(-50, 0, 12); p.aE = V(-110, 0, 15); p.bD = V(-50, 0, -12); p.aD = V(-110, 0, -15); Agachar(ref p, 0.3f); p.cab = V(10, 0, 0); }
                    else if (i == 1) { p.bD = V(Mathf.Lerp(-60, 10, Ss(u * 2f)), 0, 20); p.aD = V(-10, 0, 0); Agachar(ref p, 0.4f); p.desloc = V(1.1f * Ss((u - 0.5f) * 3f), 0, 0); }
                    else if (i == 2) { p.desloc = V(1.1f, 0, 0); p.raiz = V(0, -30, 0); p.bE = V(-50, 0, 12); p.aE = V(-110, 0, 15); p.bD = V(-50, 0, -12); p.aD = V(-110, 0, -15); p.cab = V(5, 25, 0); }
                    else { p.desloc = V(1.1f * (1f - Ss(u * 1.6f)), 0, 0); Atirar(ref p, true, u * 1.5f); }
                    break;
                case 75: // ACABADO DE SAIR (Pastel de Bacalhau)
                    if (i == 0) { Tremer(ref p, t * 3f, 1.2f); p.bE = V(-20, 0, -70); p.bD = V(-20, 0, 70); p.aE = V(0, 0, -40 * Abs(t * 18f)); p.aD = V(0, 0, 40 * Abs(t * 18f)); }
                    else if (i == 1) { p.bE = V(-60, 0, -25); p.aE = V(-120, 0, 30 * S(t * 20f)); p.bD = V(-60, 0, 25); p.aD = V(-120, 0, -30 * S(t * 20f)); p.cab = V(-15, 0, 0); }
                    else { Vitoria(ref p, 0.8f); Saltar(ref p, (u * 3f) % 1f, 0.15f); }
                    break;
                case 76: // TESOURO (Coxinha Dourada)
                    if (i == 0) { float a = t * 8f; p.bD = V(-45 + 8 * Mathf.Sin(a), 0, -25 + 10 * Mathf.Cos(a)); p.aD = V(-95, 0, 0); p.cab = V(12, -15, 0); }
                    else if (i == 1) { Gira(ref p, u); p.bE = V(-10, 0, -100); p.bD = V(-10, 0, 100); p.salto = 0.05f * Sino(u); }
                    else { Vitoria(ref p); p.cab = V(-20, 0, 0); p.salto = 0.08f * Sino(u * 2f); }
                    break;
                case 77: // SPRAY
                    if (i == 0) { p.bD = V(-70 + 25 * S(t * 30f), 0, 15); p.aD = V(-60, 0, 0); p.cab = V(10, 0, 0); }
                    else if (i == 1) { float a = Mathf.Sin(u * 2f * PI); p.bD = V(-85 + 20 * Mathf.Cos(u * 4f * PI), 0, 25 * a); p.aD = V(-15, 0, 0); p.tr.y = -15 * a; p.cab = V(0, -20 * a, 0); p.bE = V(-10, 0, -30); }
                    else { p.desloc = V(0, 0, -0.25f * Ss(u * 2f)); p.bD = V(-60, 0, 20); p.aD = V(0, 0, 90); p.bE = V(-20, 0, -40); p.aE = V(-100, 0, 40); p.cab = V(-5, 0, 12); }
                    break;
                case 78: // AFUNDANÇO
                    if (i == 0) { Agachar(ref p, 0.25f); p.bD = V(-35 + 20 * S(t * 12f), 0, 20); p.aD = V(-30 + 20 * S(t * 12f), 0, 0); p.bE = V(-30, 0, -30); p.cab = V(10, 0, 0); }
                    else if (i == 1) { Agachar(ref p, 0.55f * Ss(u * 2f)); p.bD = V(-60, 0, 10); p.aD = V(-60, 0, 0); p.bE = V(-50, 0, -20); }
                    else if (i == 2) { BracoAr(ref p, true); p.aD = V(-40 * Ss(u * 2f - 1f), 0, 0); p.bE = V(0, 0, -60); Saltar(ref p, u * 0.55f, 0.6f); p.salto = 0.55f * Sino(Mathf.Min(1f, u * 0.6f)); }
                    else { p.salto = 0.55f * (1f - Ss(u * 2.5f)); BracoAr(ref p, true, 0.4f + 0.6f * Abs(t * 8f)); Agachar(ref p, 0.3f * Sino(u * 2f)); }
                    break;
                case 79: // DOCES OU TRAVESSURAS
                    if (i == 0) { SeguraDois(ref p, -5); Saltar(ref p, (u * 3f) % 1f, 0.07f); p.cab = V(0, 0, 10 * S(t * 4f)); }
                    else if (i == 1) { float k = Sino(u * 1.2f); Garras(ref p); p.bE.x -= 60 * k; p.bD.x -= 60 * k; p.tr.x = 20 * k; p.desloc = V(0, 0, 0.25f * k); p.cab = V(-10, 0, 0); }
                    else { Gira(ref p, u); p.bE = V(-10, 0, -90); p.bD = V(-10, 0, 90); p.salto = 0.05f * Sino(u); }
                    break;
                case 80: // SALTO NO RALI
                    if (i == 0) { int q = Mathf.FloorToInt(t * 10f); float v = 40 * S(t * 3f); p.bE = V(-75, 0, -8); p.aE = V(-45, 0, v); p.bD = V(-75, 0, 8); p.aD = V(-45, 0, v); p.tr.z = 8 * Ruido(q, 4); p.pE = V(0, 0, -10); p.pD = V(0, 0, 10); }   // 21/12: de pé, a rodar um volante imaginário (agachado sem kart parecia a voar)
                    else if (i == 1) { p.bE = V(-75, 0, -8); p.aE = V(-45, 0, 0); p.bD = V(-75, 0, 8); p.aD = V(-45, 0, 0); p.salto = 0.45f * Sino(u); p.pE = p.pD = V(-40, 0, 0); p.cE = p.cD = V(60, 0, 0); p.raiz = V(-10 * Sino(u), 0, 0); }
                    else { if (u < 0.5f) { Boca(ref p, true); p.bD.z = 40; p.aD.z = 30 * S(t * 18f); } else { p.bD = V(-60, 0, 20); p.aD = V(0, 0, 90); } Agachar(ref p, 0.3f * (1f - Ss(u * 3f))); }
                    break;
                case 81: // RECEITA MÉDICA
                    if (i == 0) { Apontar(ref p, true, -20); p.aD = V(-20, 0, 0); p.cab = V(15, 0, 25); p.tr.x = 15; }
                    else if (i == 1) { Segura(ref p, false, 10); p.bD = V(-45, 0, 0); p.aD = V(-95 + 6 * S(t * 25f), 0, -20); p.cab = V(25, 0, 0); }
                    else { Apontar(ref p, true); p.cab = V(10 * Abs(t * 4f), 0, 0); p.bE = V(-20, 0, -40); p.aE = V(-100, 0, 40); }
                    break;
                case 82: // BRONZEADO
                    if (i == 0) { p.bE = V(-50, 0, 20); p.aE = V(-60, 0, 0); p.bD = V(-50, 0, -20 + 15 * S(t * 10f)); p.aD = V(-100, 0, 0); p.cab = V(15, 0, 0); }
                    else if (i == 1) { p.bE = V(-10, 0, -140); p.aE = V(0, 0, -115); Boca(ref p, true); p.tr.x = -18; p.cab = V(-20, 0, 0); Ancas(ref p, t, 2f, 0.4f); }
                    else { Bicep(ref p); p.cab = V(-10, 20, 0); p.tr.x = -6; }
                    break;
                case 83: // KICKFLIP
                    p.raiz = V(0, 80, 0); p.cab = V(0, -75, 0);
                    if (i == 0) { p.pD = V(-30 * Pos(t * 6f), 0, 20); p.cD = V(40 * Pos(t * 6f), 0, 0); p.pE = V(0, 0, -10); p.cE = V(25, 0, 0); p.bE = V(-10, 0, -60); p.bD = V(-10, 0, 60); }
                    else if (i == 1) { p.salto = 0.55f * Sino(u); p.pE = V(-50, 0, -15); p.pD = V(-30, 0, 15); p.cE = p.cD = V(90, 0, 0); p.bE = V(-30, 0, -90); p.bD = V(-30, 0, 90); }
                    else if (i == 2) { Agachar(ref p, 0.5f * Sino(u)); p.pE.z = -20; p.pD.z = 20; p.bE = V(-10, 0, -80); p.bD = V(-10, 0, 80); }
                    else { Agachar(ref p, 0.6f); p.bD = V(-40, 0, 20); p.aD = V(-10, 0, 0); p.bE = V(0, 0, -120); p.cab.x = -10; }
                    break;
                case 84: // SERENATA
                    if (i == 0) { Guitarra(ref p, t, 7f); p.tr.z = 6 * S(t * 2f); p.cab = V(-5, 0, 10 * S(t * 2f)); }
                    else if (i == 1) { Guitarra(ref p, t, 3f); p.tr.x = -20; p.cab = V(-35, 0, 0); p.bD = V(-10, 0, 60); }
                    else { p.bD = V(-60, 0, 70); p.aD = V(-130, 0, 0); Venia(ref p, Sino(u) * 0.8f); p.bD = V(-60, 0, 70); p.aD = V(-130, 0, 0); }
                    break;
                case 85: // POLEGAR IMPERIAL
                    if (i == 0) { p.bE = V(30, 0, -12); p.aE = V(-90, 0, 0); p.bD = V(30, 0, 12); p.aD = V(-90, 0, 0); p.cab = V(-15, 20 * S(t * 1.5f), 0); Passada(ref p, t, 3f, 0.5f); p.bE = V(30, 0, -12); p.bD = V(30, 0, 12); }
                    else if (i == 1) { Apontar(ref p, true); p.cab = V(-10, 30 * S(u * 2f * PI), 0); p.bE = V(30, 0, -12); p.aE = V(-90, 0, 0); }
                    else if (i == 2) { float k = Ss(u * 2f); p.bD = V(Mathf.Lerp(-85, -60, k), 0, 15); p.aD = V(0, 0, 90 * k); p.cab = V(-15, 0, 0); }
                    else { p.bE = V(-30, 0, -100); p.bD = V(-30, 0, 100); p.aE = V(0, 0, -30); p.aD = V(0, 0, 30); p.cab = V(-20, 0, 0); }
                    break;
                case 86: // AURA SOMBRIA
                    if (i == 0) { p.cab = V(35, 0, 0); p.bE = V(0, 0, -20); p.aE = V(-40, 0, 0); p.bD = V(0, 0, 20); p.aD = V(-40, 0, 0); Tremer(ref p, t, 0.8f); Agachar(ref p, 0.15f); }
                    else if (i == 1) { p.cab = V(Mathf.Lerp(35, -15, Ss(u)), 0, 0); p.bE = V(-10, 0, -45 * Ss(u)); p.bD = V(-10, 0, 45 * Ss(u)); Levitar(ref p, t, 0.15f * Ss(u)); }
                    else { Apontar(ref p, false, 10); p.aE = V(0, 0, -80); p.bD = V(-10, 0, 40); p.tr.y = 20; p.cab = V(-10, 0, 0); Levitar(ref p, t, 0.15f * (1f - Ss(u * 2f))); }
                    break;
                case 87: // TO THE MOON
                    if (i == 0) { p.bE = V(-50, 0, 0); p.aE = V(-110, 0, 0); p.cab = V(25, 0, 0); Tremer(ref p, t, 0.5f); }
                    else if (i == 1) { BracoAr(ref p, false); p.bD = V(-20, 0, 60); p.aD = V(-60, 0, 0); Saltar(ref p, u, 0.35f); p.cab = V(-25, 0, 0); }
                    else { p.bE = V(-150, 0, 5); p.bD = V(-150, 0, -5); p.aE = p.aD = Vector3.zero; p.tr.x = -10; p.cab = V(-30, 0, 0); p.salto = 0.04f * S(t * 10f); }
                    break;
                case 88: // PRENDA SURPRESA
                    if (i == 0) { SeguraDois(ref p, 25); p.bD = V(-55, 0, 25); p.cab = V(0, 0, 25); p.tr.z = 8 * S(t * 12f); }
                    else if (i == 1) { float k = Ss(u * 2f); p.bE = V(-50, 0, -20 - 50 * k); p.bD = V(-50, 0, 20 + 50 * k); p.aE = V(-60, 0, 0); p.aD = V(-60, 0, 0); p.cab = V(15, 0, 0); }
                    else if (i == 2) { Vitoria(ref p); Saltar(ref p, u, 0.3f); p.cab = V(-20, 0, 0); }
                    else { p.bE = V(-30, 0, 25); p.aE = V(-120, 0, 30); p.bD = V(-30, 0, -25); p.aD = V(-120, 0, -30); p.tr.z = 8 * S(t * 3f); p.cab = V(0, 0, 12 * S(t * 3f)); }
                    break;
                case 89: // BOLA DE NEVE
                    if (i == 0) { Agachar(ref p, 0.55f); p.bE = V(-60, 0, -5); p.aE = V(-30 + 15 * S(t * 12f), 0, 0); p.bD = V(-60, 0, 5); p.aD = V(-30 - 15 * S(t * 12f), 0, 0); p.cab = V(20, 0, 0); }
                    else if (i == 1) { Atirar(ref p, true, u * 0.25f); }
                    else if (i == 2) { Atirar(ref p, true, 0.25f + u * 0.75f); }
                    else { Boca(ref p, true); Boca(ref p, false); p.bD.z = 15; p.bE.z = -15; Saltar(ref p, (u * 2f) % 1f, 0.08f); p.cab = V(10, 0, 0); }
                    break;
                case 90: // MARCADOR
                    if (i == 0) { SeguraDois(ref p, 5); if (u > 0.5f) { p.bD = V(-35, 0, Mathf.Lerp(10, -30, Ss((u - 0.5f) * 3f))); } p.cab = V(22, 0, 0); }
                    else if (i == 1) { p.bE = V(-30, 0, 25); p.aE = V(-120, 0, 30); p.bD = V(-30, 0, -25); p.aD = V(-120, 0, -30); p.tr.z = 8 * S(t * 2.5f); p.cab = V(-5, 0, 12 * S(t * 2.5f)); }
                    else { BracoAr(ref p, false); p.bD = V(-20, 0, 40); p.aD = V(-60, 0, 0); p.cab = V(-20, 0, 0); p.salto = 0.05f * Sino(u * 2f); }
                    break;
            }
            return p;
        }
    }
}
