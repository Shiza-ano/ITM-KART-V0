using UnityEngine;

namespace ITMJogo
{
    // Sons curtos dos menus e das moedas, criados por código (não precisam de ficheiros de áudio).
    public static class ITMSons
    {
        static AudioSource fonte;
        static AudioClip clique, passar, moeda, caixa;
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
    }
}
