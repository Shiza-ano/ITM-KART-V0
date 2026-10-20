using UnityEngine;

namespace ITMJogo
{
    // Sons curtos dos menus e das moedas, criados por código (não precisam de ficheiros de áudio).
    public static class ITMSons
    {
        static AudioSource fonte;
        static AudioClip clique, passar, moeda, caixa, fanfarra, triste, compra, erro;
        static float ultimoPassar;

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

        public static void Clique()
        {
            if (clique == null) clique = Bip("clique", 0.09f, 880f, 1320f, 0.35f, false);
            Fonte().PlayOneShot(clique);
        }

        static AudioClip bipContagem, bipPartir;
        // bips da contagem 3-2-1 e do PARTIR!
        public static void Contagem(bool partir)
        {
            if (bipContagem == null) bipContagem = Bip("contagem", 0.22f, 660f, 660f, 0.3f, true);
            if (bipPartir == null) bipPartir = Bip("partir", 0.45f, 990f, 990f, 0.32f, true);
            Fonte().PlayOneShot(partir ? bipPartir : bipContagem);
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
            if (caixa == null) caixa = Bip("caixa", 0.35f, 300f, 1200f, 0.3f, true);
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
    }
}
