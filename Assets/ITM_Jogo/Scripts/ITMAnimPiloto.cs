using ITMPersonagens;
using KartGame.KartSystems;
using UnityEngine;

namespace ITMJogo
{
    // Animações do piloto DENTRO do kart (v0.6.2), por cima da pose sentada:
    //  - TONTO: levou com um item -> a cabeça abana e andam estrelinhas à volta dela (enquanto está atordoado)
    //  - FESTEJAR: acertou num adversário ou fez um ULTRA mini-turbo -> punho no ar
    //  - SALTO: salto / truque -> braços para cima enquanto está no ar
    // Uso: ITMAnimPiloto.De(kart)?.Tocar(ITMAnimPiloto.Tipo.Tonto, 1.6f);
    public class ITMAnimPiloto : MonoBehaviour
    {
        public enum Tipo { Nenhuma, Tonto, Festejar, Salto, OlharTras, Vencer }
        // v0.9o: CARAS COM EXPRESSÃO (piscar de olhos, boca aberta a gritar, sobrancelhas zangadas, sorriso grande) e
        // novas animações: OLHAR PARA TRÁS (quando alguém te passa: cabeça para trás, cara zangada), punho no ar quando
        // passas alguém, VENCER (os dois braços no ar). As peças da cara encontram-se pelo nome (Olho, Brilho, Sorriso,
        // Boca, Sobrancelha, Sobrolho), por isso funciona em todas as personagens que têm cara.

        ITMRig rig;
        Quaternion qCab, qBE, qBD, qAE, qAD, qTr;
        Tipo tipo; float t, dur;
        Transform[] estrelas;
        float alturaCabeca = 1f;

        public static ITMAnimPiloto De(ArcadeKart k)
        {
            if (k == null) return null;
            foreach (var tr in k.GetComponentsInChildren<Transform>(true))
            {
                if (!tr.name.StartsWith("Piloto ITM: ")) continue;
                var a = tr.GetComponent<ITMAnimPiloto>();
                if (a == null) a = tr.gameObject.AddComponent<ITMAnimPiloto>();
                return a;
            }
            return null;
        }

        class PecaCara { public Transform t; public Vector3 esc, pos; public Quaternion rot; public int tipo; }   // 0 olho · 1 boca · 2 sobrancelha
        readonly System.Collections.Generic.List<PecaCara> cara = new System.Collections.Generic.List<PecaCara>();
        float piscaEm = 3f, piscaT = -1f;
        KartGame.KartSystems.ArcadeKart kart;
        int posAnt = -1; float posT;

        void Start()
        {
            rig = GetComponent<ITMRig>();
            if (rig == null) { enabled = false; return; }
            kart = GetComponentInParent<KartGame.KartSystems.ArcadeKart>();
            if (rig.cabeca != null)
                foreach (var t in rig.cabeca.GetComponentsInChildren<Transform>(true))
                {
                    string n = t.name;
                    int tp = n.StartsWith("Olho") || n.StartsWith("Brilho") || n.StartsWith("HD_Brilho") ? 0
                           : n.StartsWith("Sorriso") || n.StartsWith("Boca") || n.StartsWith("Dentes") ? 1
                           : n.StartsWith("Sobrancelha") || n.StartsWith("Sobrolho") ? 2 : -1;
                    if (tp >= 0 && t.GetComponent<Renderer>() != null)
                        cara.Add(new PecaCara { t = t, esc = t.localScale, pos = t.localPosition, rot = t.localRotation, tipo = tp });
                }
            qCab = Q(rig.cabeca); qBE = Q(rig.bracoE); qBD = Q(rig.bracoD);
            qAE = Q(rig.antebracoE); qAD = Q(rig.antebracoD); qTr = Q(rig.tronco);
            var rs = GetComponentsInChildren<Renderer>();
            if (rs.Length > 0)
            {
                Bounds b = rs[0].bounds;
                foreach (var r in rs) b.Encapsulate(r.bounds);
                alturaCabeca = b.size.y;
            }
        }

        static Quaternion Q(Transform o) { return o != null ? o.localRotation : Quaternion.identity; }
        static void A(Transform o, Quaternion b, Vector3 e) { if (o != null) o.localRotation = b * Quaternion.Euler(e); }

        public void Tocar(Tipo novo, float duracao)
        {
            // o tonto tem prioridade: não se festeja a meio de um pião
            if (tipo == Tipo.Tonto && t < dur && novo != Tipo.Tonto) return;
            tipo = novo; t = 0f; dur = Mathf.Max(0.2f, duracao);
            MostrarEstrelas(novo == Tipo.Tonto);
        }

        void MostrarEstrelas(bool sim)
        {
            if (sim && estrelas == null && rig != null && rig.cabeca != null)
            {
                estrelas = new Transform[3];
                for (int i = 0; i < 3; i++)
                {
                    var g = ITMPowerups.Peca(PrimitiveType.Sphere, null, Vector3.zero, Vector3.one, new Color(1f, 0.85f, 0.2f, 1f));
                    g.name = "Estrela";
                    g.layer = gameObject.layer;
                    estrelas[i] = g.transform;
                }
            }
            if (estrelas != null) foreach (var e in estrelas) if (e != null) e.gameObject.SetActive(sim);
        }

        void Update()
        {
            // passou alguém / alguém passou-te (só durante a corrida, no máximo de 3 em 3 s)
            var p = ITMPista.Atual;
            if (kart == null || p == null || !p.Comecou) return;
            int pos = p.Posicao(kart);
            if (posAnt < 0) { posAnt = pos; return; }
            if (pos != posAnt && Time.time - posT > 3f && (tipo == Tipo.Nenhuma || t >= dur))
            {
                if (pos > posAnt) Tocar(Tipo.OlharTras, 1.3f); else Tocar(Tipo.Festejar, 0.8f);
                posT = Time.time;
            }
            posAnt = pos;
        }

        // expressão da cara (corre sempre, mesmo sem animação)
        void Cara()
        {
            if (cara.Count == 0) return;
            piscaEm -= Time.deltaTime;
            if (piscaEm <= 0f) { piscaT = 0f; piscaEm = Random.Range(2.5f, 5f); }
            float pisca = 1f;
            if (piscaT >= 0f) { piscaT += Time.deltaTime; pisca = piscaT < 0.13f ? Mathf.Lerp(1f, 0.1f, Mathf.Sin(piscaT / 0.13f * Mathf.PI)) : 1f; if (piscaT >= 0.13f) piscaT = -1f; }
            bool ativo = tipo != Tipo.Nenhuma && t < dur;
            Vector3 olho = new Vector3(1f, pisca, 1f), boca = Vector3.one; float sob = 0f, sobRot = 0f;
            if (ativo)
            {
                switch (tipo)
                {
                    case Tipo.Tonto: olho = new Vector3(1.1f, 0.35f + 0.25f * Mathf.Abs(Mathf.Sin(t * 8f)), 1f); boca = new Vector3(1.3f, 1.9f, 1f); sob = 0.025f; break;
                    case Tipo.Festejar: case Tipo.Salto: case Tipo.Vencer: boca = new Vector3(1.25f, 1.6f, 1f); sob = 0.02f; olho.y *= 1.08f; break;
                    case Tipo.OlharTras: boca = new Vector3(0.85f, 0.6f, 1f); sobRot = 16f; sob = -0.01f; break;
                }
            }
            foreach (var c in cara)
            {
                if (c.t == null) continue;
                if (c.tipo == 0) c.t.localScale = Vector3.Scale(c.esc, olho);
                else if (c.tipo == 1) c.t.localScale = Vector3.Scale(c.esc, boca);
                else
                {
                    c.t.localPosition = c.pos + Vector3.up * sob;
                    float lado = c.pos.x >= 0f ? 1f : -1f;
                    c.t.localRotation = c.rot * Quaternion.Euler(0f, 0f, -lado * sobRot);
                }
            }
        }

        void LateUpdate()
        {
            Cara();
            if (rig == null || rig.plano || tipo == Tipo.Nenhuma) return;
            t += Time.deltaTime;
            float k = Mathf.Clamp01(t / dur);
            // entra e sai suave (0 -> 1 -> 0)
            float peso = Mathf.Min(1f, Mathf.Min(t / 0.15f, (dur - t) / 0.2f));
            peso = Mathf.Clamp01(peso);
            switch (tipo)
            {
                case Tipo.Tonto:
                    A(rig.cabeca, qCab, new Vector3(10f * Mathf.Sin(t * 9f), 25f * Mathf.Sin(t * 6f), 18f * Mathf.Sin(t * 7.3f)) * peso);
                    A(rig.tronco, qTr, new Vector3(0f, 0f, 8f * Mathf.Sin(t * 5f)) * peso);
                    if (estrelas != null && rig.cabeca != null)
                    {
                        float esc = transform.lossyScale.y;
                        Vector3 c = rig.cabeca.position + Vector3.up * alturaCabeca * 0.35f;
                        for (int i = 0; i < estrelas.Length; i++)
                        {
                            if (estrelas[i] == null) continue;
                            float a = t * 7f + i * 2.094f;
                            estrelas[i].position = c + new Vector3(Mathf.Cos(a), 0.15f * Mathf.Sin(a * 2f), Mathf.Sin(a)) * alturaCabeca * 0.32f;
                            estrelas[i].localScale = Vector3.one * alturaCabeca * 0.09f;
                        }
                    }
                    break;
                case Tipo.Festejar:
                {
                    // braço direito no ar com o punho a abanar, cabeça a acenar
                    float s = Mathf.Sin(t * 14f);
                    A(rig.bracoD, qBD, new Vector3(-150f + 15f * s, 0f, 20f) * peso);
                    A(rig.antebracoD, qAD, new Vector3(-20f, 0f, 0f) * peso);
                    A(rig.cabeca, qCab, new Vector3(-10f * Mathf.Abs(s), 0f, 0f) * peso);
                    break;
                }
                case Tipo.OlharTras:
                {
                    // vira a cabeça para trás por cima do ombro (para o lado de fora da curva) e abana o punho
                    float lado = Mathf.Sin(GetInstanceID()) >= 0f ? 1f : -1f;
                    A(rig.cabeca, qCab, new Vector3(0f, 75f * lado, 0f) * peso);
                    A(rig.tronco, qTr, new Vector3(0f, 18f * lado, 0f) * peso);
                    A(lado > 0 ? rig.bracoD : rig.bracoE, lado > 0 ? qBD : qBE, new Vector3(-95f + 12f * Mathf.Sin(t * 16f), 0f, 0f) * peso);
                    break;
                }
                case Tipo.Vencer:
                {
                    float s2 = Mathf.Sin(t * 12f);
                    A(rig.bracoE, qBE, new Vector3(-165f + 12f * s2, 0f, -20f) * peso);
                    A(rig.bracoD, qBD, new Vector3(-165f - 12f * s2, 0f, 20f) * peso);
                    A(rig.cabeca, qCab, new Vector3(-15f, 10f * s2, 0f) * peso);
                    break;
                }
                case Tipo.Salto:
                    A(rig.bracoE, qBE, new Vector3(-160f, 0f, -25f) * peso);
                    A(rig.bracoD, qBD, new Vector3(-160f, 0f, 25f) * peso);
                    A(rig.cabeca, qCab, new Vector3(-12f, 0f, 0f) * peso);
                    break;
            }
            if (k >= 1f)
            {
                // volta à pose sentada
                A(rig.cabeca, qCab, Vector3.zero); A(rig.bracoE, qBE, Vector3.zero); A(rig.bracoD, qBD, Vector3.zero);
                A(rig.antebracoE, qAE, Vector3.zero); A(rig.antebracoD, qAD, Vector3.zero); A(rig.tronco, qTr, Vector3.zero);
                tipo = Tipo.Nenhuma;
                MostrarEstrelas(false);
            }
        }

        void OnDestroy()
        {
            if (estrelas != null) foreach (var e in estrelas) if (e != null) Destroy(e.gameObject);
        }
    }
}
