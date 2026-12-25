using System.Collections.Generic;
using ITMPersonagens;
using UnityEngine;

namespace ITMJogo
{
    // 23/12 (noite) VIDA NAS PERSONAGENS: andar, correr, saltar, estar parado e sentar-se com o corpo todo. Joelhos e cotovelos
    // dobram, a anca balança para o lado do pé que está no chão, os ombros rodam ao contrário da anca, o corpo sobe e desce
    // (o pé de apoio fica sempre no chão, medido em cada fotograma) e parado respira, muda o peso, olha à volta e faz gestos.
    // Cada personagem tem o seu andar (as pesadas gingam mais e dão menos passos; as nervosas dão passos curtos).
    public class ITMAndar : MonoBehaviour
    {
        public bool semGestos;
        ITMRig rig; Transform corpo; int id;
        Quaternion qTr, qCab, qBE, qBD, qAE, qAD, qPE, qPD, qCE, qCD, qCauda, qCorpo; Vector3 p0;
        float L1 = 0.27f, L2 = 0.29f, abrir, fase, wAnda, wCorre, wAr, aterra = 9f, curva, yawAnt; bool noArAntes, pronto;
        // estilo de cada um: ginga (anca), braços, cadência, inclinação do tronco
        float ginga = 1f, bracos = 1f, cadencia = 1f, inclina;
        // parado
        float tOlhar, olharY, olharX, olharYa, olharXa, tGesto, gT, gDur, pesoT, peso, pesoA; int gesto = -1;
        ITMEmote danca; float tParado;

        public static ITMAndar De(ITMRig r, int id)
        {
            if (r == null) return null;
            var a = r.GetComponent<ITMAndar>(); if (a == null) a = r.gameObject.AddComponent<ITMAndar>();
            a.id = id; a.Preparar(r); return a;
        }
        static Quaternion Q(Transform t) { return t != null ? t.localRotation : Quaternion.identity; }
        static void Ap(Transform t, Quaternion q, Vector3 e) { if (t != null) t.localRotation = q * Quaternion.Euler(e); }

        void Preparar(ITMRig r)
        {
            if (pronto) return; pronto = true; rig = r; corpo = r.transform; if (r.sentado) r.Sentar(false);
            qTr = Q(r.tronco); qCab = Q(r.cabeca); qBE = Q(r.bracoE); qBD = Q(r.bracoD); qAE = Q(r.antebracoE); qAD = Q(r.antebracoD);
            qPE = Q(r.pernaE); qPD = Q(r.pernaD); qCE = Q(r.canelaE); qCD = Q(r.canelaD); qCauda = Q(r.cauda); qCorpo = corpo.localRotation; p0 = corpo.localPosition;
            float chao = corpo.parent != null ? corpo.parent.position.y : corpo.position.y;
            if (r.pernaD != null && r.canelaD != null) { L1 = Mathf.Max(0.05f, r.pernaD.position.y - r.canelaD.position.y); L2 = Mathf.Max(0.05f, r.canelaD.position.y - chao); }
            else if (r.pernaD != null) { float h = Mathf.Max(0.1f, r.pernaD.position.y - chao); L1 = h * 0.48f; L2 = h * 0.52f; }
            var pele = GetComponentInChildren<ITMPele>();
            if (pele != null && r.bracoD != null) { float omb = Mathf.Abs(corpo.InverseTransformPoint(r.bracoD.position).x); abrir = Mathf.Clamp(Mathf.Atan2(Mathf.Max(0f, pele.meia - omb * 0.9f), 0.42f) * Mathf.Rad2Deg * 1.2f, 0f, 30f); }
            var g = new System.Random(id * 7919 + 13); System.Func<float, float, float> A = (a, b) => a + (float)g.NextDouble() * (b - a);
            ginga = A(0.7f, 1.35f); bracos = A(0.75f, 1.3f); cadencia = A(0.92f, 1.1f); inclina = A(-3f, 1.5f);
            if (abrir > 8f) { ginga = 1.9f; bracos = 0.8f; cadencia = 0.86f; }          // corpos largos: andar de pinguim
            fase = Random.value * 6.28f; tOlhar = Random.value * 2f; tGesto = Random.Range(3f, 9f); pesoA = Random.value < 0.5f ? -1f : 1f; peso = pesoA; pesoT = Random.Range(3f, 7f); yawAnt = corpo.eulerAngles.y;
        }

        struct P { public Vector3 tr, cab, bE, bD, aE, aD, pE, pD, cE, cD, corpo, des; }
        static P Mix(P a, P b, float w)
        {
            if (w <= 0f) return a; if (w >= 1f) return b;
            return new P { tr = Vector3.Lerp(a.tr, b.tr, w), cab = Vector3.Lerp(a.cab, b.cab, w), bE = Vector3.Lerp(a.bE, b.bE, w), bD = Vector3.Lerp(a.bD, b.bD, w), aE = Vector3.Lerp(a.aE, b.aE, w), aD = Vector3.Lerp(a.aD, b.aD, w), pE = Vector3.Lerp(a.pE, b.pE, w), pD = Vector3.Lerp(a.pD, b.pD, w), cE = Vector3.Lerp(a.cE, b.cE, w), cD = Vector3.Lerp(a.cD, b.cD, w), corpo = Vector3.Lerp(a.corpo, b.corpo, w), des = Vector3.Lerp(a.des, b.des, w) };
        }
        static float Bossa(float f, float c, float l) { float d = Mathf.Abs(Mathf.DeltaAngle(f * 360f, c * 360f)) / 360f / l; return d >= 1f ? 0f : 0.5f + 0.5f * Mathf.Cos(d * Mathf.PI); }

        // uma perna no instante f (0..1): 0 = o calcanhar pousa à frente, 0,5 = o pé sai atrás, 0,5–1 vai pelo ar com o joelho dobrado
        static void Perna(float f, float amp, float corre, out float coxa, out float joelho)
        {
            f -= Mathf.Floor(f);
            float ap = Mathf.Lerp(0.58f, 0.42f, corre), u = f < ap ? Mathf.Cos(f / ap * Mathf.PI) : -Mathf.Cos((f - ap) / (1f - ap) * Mathf.PI);
            coxa = u * amp + amp * Mathf.Lerp(0.02f, 0.34f, corre) + Bossa(f, 0.82f, 0.22f) * Mathf.Lerp(7f, 18f, corre);
            joelho = Mathf.Lerp(0.5f, 14f, corre) + Bossa(f, 0.13f, 0.14f) * Mathf.Lerp(6f, 26f, corre) + Bossa(f, Mathf.Lerp(0.72f, 0.66f, corre), 0.27f) * Mathf.Lerp(50f, 98f, corre);
        }

        P Andar(float vel, float dt)
        {
            float corre = Mathf.Clamp01((vel - 2.4f) / 3.6f), amp = Mathf.Lerp(27f, 40f, corre) * Mathf.Lerp(0.8f, 1f, Mathf.Clamp01(vel / 1.5f));
            float passada = 2f * (L1 + L2) * Mathf.Sin(amp * Mathf.Deg2Rad) * Mathf.Lerp(1.22f, 2.5f, corre);          // metros por passo
            fase += dt * Mathf.Min(vel * Mathf.PI / Mathf.Max(0.12f, passada), 17f) * cadencia; if (fase > 62.83185f) fase -= 62.83185f;
            float f = fase / (2f * Mathf.PI), s = Mathf.Sin(fase), c = Mathf.Cos(fase), c2 = Mathf.Cos(fase * 2f);
            float cE, jE, cD, jD; Perna(f, amp, corre, out cE, out jE); Perna(f + 0.5f, amp, corre, out cD, out jD);
            var p = new P(); float b = bracos * Mathf.Lerp(24f, 44f, corre), dob = Mathf.Lerp(13f, 78f, corre), g = ginga * Mathf.Lerp(1f, 0.6f, corre);
            float jnt = abrir > 8f ? -1.5f : Mathf.Lerp(2.6f, 1f, corre);   // 25/12: os pés caem quase na mesma linha (antes andavam de pernas abertas)
            p.pE = new Vector3(-cE, 0, jnt); p.pD = new Vector3(-cD, 0, -jnt); p.cE = new Vector3(jE, 0, 0); p.cD = new Vector3(jD, 0, 0);
            // braço contrário à perna; o cotovelo fecha quando a mão vem para a frente
            p.bE = new Vector3(c * b, 0, -3f - 7f * corre); p.bD = new Vector3(-c * b, 0, 3f + 7f * corre);
            p.aE = new Vector3(-dob - Mathf.Max(0f, -c) * 16f, 0, 0); p.aD = new Vector3(-dob - Mathf.Max(0f, c) * 16f, 0, 0);
            p.corpo = new Vector3(Mathf.Lerp(0f, 7f, corre), -c * 6f, s * 1.5f * g);                                     // anca: roda e tomba para o pé de apoio
            p.tr = new Vector3(Mathf.Lerp(-1f, 9f, corre) + inclina * (1f - corre) + c2 * 1.6f, c * 11f, -s * 3.4f * g);      // ombros ao contrário
            p.cab = new Vector3(-Mathf.Lerp(-1f, 13f, corre) - inclina * (1f - corre) - c2 * 2.2f, -c * 6f, s * 1.6f * g);
            p.des = new Vector3(-s * 0.022f * g, Mathf.Max(0f, Mathf.Cos(fase * 2f - 2.6f)) * 0.07f * corre, 0f);
            return p;
        }

        P Parado(float dt)
        {
            float t = Time.time + id * 1.7f, resp = Mathf.Sin(t * 1.9f);
            pesoT -= dt; if (pesoT <= 0f) { pesoA = -pesoA; pesoT = Random.Range(3.5f, 8f); } peso = Mathf.MoveTowards(peso, pesoA, dt * 1.6f); float w = Mathf.SmoothStep(-1f, 1f, peso * 0.5f + 0.5f);
            tOlhar -= dt; if (tOlhar <= 0f) { bool frente = Random.value < 0.4f; olharYa = frente ? 0f : Random.Range(-48f, 48f); olharXa = frente ? 0f : Random.Range(-10f, 12f); tOlhar = Random.Range(1.2f, 3.6f); }
            olharY = Mathf.Lerp(olharY, olharYa, 1f - Mathf.Exp(-6f * dt)); olharX = Mathf.Lerp(olharX, olharXa, 1f - Mathf.Exp(-6f * dt));
            var p = new P();
            p.des = new Vector3(w * 0.035f, 0f, 0f); p.corpo = new Vector3(0, olharY * 0.08f, -w * 2.2f);
            p.tr = new Vector3(resp * 1.6f + 1f, olharY * 0.18f, w * 3f); p.cab = new Vector3(olharX - resp * 1f, olharY * 0.7f, -w * 1.5f);
            float eq = Mathf.Max(0f, w), dr = Mathf.Max(0f, -w);     // a perna que descansa dobra um pouco
            p.pE = new Vector3(-12f * eq, 0, -0.5f + w * 2.2f); p.cE = new Vector3(20f * eq + 1f, 0, 0); p.pD = new Vector3(-12f * dr, 0, 0.5f + w * 2.2f); p.cD = new Vector3(20f * dr + 1f, 0, 0);
            p.bE = new Vector3(2f + resp * 1.5f, 0, -3f - resp * 1.6f); p.bD = new Vector3(2f + resp * 1.5f, 0, 3f + resp * 1.6f); p.aE = new Vector3(-14f - resp * 2f, 0, 0); p.aD = new Vector3(-14f - resp * 2f, 0, 0);
            // de vez em quando um gesto
            if (gesto < 0) { if (!semGestos) tGesto -= dt; if (tGesto <= 0f) { gesto = Random.Range(0, 8); gT = 0f; gDur = gesto == 6 ? 0.9f : Random.Range(2.4f, 4.2f); } }
            else
            {
                gT += dt; float e = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(gT / 0.35f)) * Mathf.SmoothStep(0f, 1f, Mathf.Clamp01((gDur - gT) / 0.35f)); var q = p; float r = gT;
                switch (gesto)
                {
                    case 0: q.bE = new Vector3(8, 0, -36); q.bD = new Vector3(8, 0, 36); q.aE = new Vector3(-55, 0, 62); q.aD = new Vector3(-55, 0, -62); q.tr.x -= 4f; break;                                  // mãos na anca
                    case 1: q.bE = new Vector3(-48, 26, -8); q.bD = new Vector3(-54, -26, 8); q.aE = new Vector3(-66, 34, 0); q.aD = new Vector3(-66, -34, 0); q.cab.z += 5f; break;                             // braços cruzados
                    case 2: q.bD = new Vector3(0, 0, 118); q.aD = new Vector3(0, 0, 112 + 10f * Mathf.Sin(r * 13f)); q.cab = new Vector3(9, -8, -9); break;                                                        // coçar a cabeça
                    case 3: q.bE = new Vector3(-150, 0, -26); q.bD = new Vector3(-150, 0, 26); q.aE = new Vector3(-40, 0, 0); q.aD = new Vector3(-40, 0, 0); q.tr = new Vector3(-11, 0, Mathf.Sin(r * 2.4f) * 8f); q.cab = new Vector3(-12, 0, 0); break;   // espreguiçar
                    case 4: q.bD = new Vector3(-52, -14, 6); q.aD = new Vector3(-78, -10, 0); q.cab = new Vector3(20, 10, 0); break;                                                                                // ver o telemóvel
                    case 5: q.pD = new Vector3(-14, 8, 6); q.cD = new Vector3(8 + 9f * Mathf.Abs(Mathf.Sin(r * 7f)), 0, 0); q.cab.y += Mathf.Sin(r * 7f) * 3f; q.tr.x += Mathf.Abs(Mathf.Sin(r * 7f)) * 2f; break;   // bater o pé
                    case 6: float h = Mathf.Sin(Mathf.Clamp01(r / gDur) * Mathf.PI); q.des.y += h * 0.13f; q.pE.x = q.pD.x = -26f * h; q.cE.x = q.cD.x = 44f * h; q.bE = new Vector3(-20, 0, -40f * h); q.bD = new Vector3(-20, 0, 40f * h); break;   // saltinho
                    default: q.bD = new Vector3(0, 0, 128); q.aD = new Vector3(0, 0, 30f + 28f * Mathf.Sin(r * 9f)); q.cab = new Vector3(-4, olharY * 0.5f, 7f); q.tr.z += 4f; break;                               // acenar
                }
                p = Mix(p, q, e); if (gT >= gDur) { gesto = -1; tGesto = Random.Range(4f, 11f); }
            }
            return p;
        }

        // chamar uma vez por fotograma: velocidade no chão (m/s), se está no chão e a velocidade vertical
        public void Mover(float vel, bool noChao, float vy, float dt)
        {
            if (rig == null || dt <= 0f) return; PararDanca();
            wAnda = Mathf.MoveTowards(wAnda, vel > 0.15f ? 1f : 0f, dt * 6f); wAr = Mathf.MoveTowards(wAr, noChao ? 0f : 1f, dt * (noChao ? 12f : 8f));
            if (noChao && noArAntes) aterra = 0f; noArAntes = !noChao; aterra += dt;
            float yaw = corpo.eulerAngles.y, rod = Mathf.DeltaAngle(yawAnt, yaw) / dt; yawAnt = yaw; curva = Mathf.Lerp(curva, Mathf.Clamp(rod * 0.045f, -14f, 14f), 1f - Mathf.Exp(-8f * dt));
            if (rig.plano) { corpo.localRotation = qCorpo * Quaternion.Euler(0, Mathf.Sin(Time.time * 1.7f) * 5f * (1f - wAnda), Mathf.Sin(fase += dt * vel * 4f) * 7f * wAnda); corpo.localPosition = p0 + Vector3.up * Mathf.Abs(Mathf.Sin(fase)) * 0.08f * wAnda; return; }
            var par = Parado(dt); if (wAnda > 0.01f) { gesto = -1; par = Mix(par, Andar(Mathf.Max(vel, 0.6f), dt), Mathf.SmoothStep(0f, 1f, wAnda)); }
            if (wAr > 0f)
            {
                float sobe = Mathf.Clamp(vy / 7f, -1f, 1f); var ar = par;    // a subir encolhe as pernas, a cair abre os braços e estica-as para o chão
                ar.pE = new Vector3(-38f - 22f * sobe, 0, -4); ar.pD = new Vector3(-14f - 14f * sobe, 0, 4); ar.cE = new Vector3(52f + 26f * sobe, 0, 0); ar.cD = new Vector3(34f + 24f * sobe, 0, 0);
                ar.bE = new Vector3(-40f * sobe - 24f, 0, -62f + 24f * sobe); ar.bD = new Vector3(-40f * sobe - 24f, 0, 62f - 24f * sobe); ar.aE = ar.aD = new Vector3(-34f, 0, 0); ar.tr = new Vector3(7f - 5f * sobe, 0, 0); ar.cab = new Vector3(-6f - 6f * sobe, 0, 0); ar.des = Vector3.zero;
                par = Mix(par, ar, wAr);
            }
            if (aterra < 0.32f) { float k = Mathf.Sin(aterra / 0.32f * Mathf.PI); par.pE.x -= 34f * k; par.pD.x -= 34f * k; par.cE.x += 66f * k; par.cD.x += 66f * k; par.tr.x += 14f * k; par.cab.x -= 6f * k; par.bE.z -= 16f * k; par.bD.z += 16f * k; }
            par.corpo.z -= curva * wAnda; par.cab.y += curva * 0.8f;
            Por(par, true, 0f, 1f - wAr);
        }

        // sentado: 'assento' = altura do assento acima do chão da personagem. Os joelhos dobram e as pernas balançam.
        public void Sentado(float assento, float dt)
        {
            if (rig == null) return; PararDanca(); wAnda = 0f; var p = Parado(dt); float t = Time.time + id;
            p.tr.x = -8f + Mathf.Sin(t * 1.9f) * 1.2f; p.cab.x += 6f; p.corpo = Vector3.zero; p.des = Vector3.zero;
            p.pE = new Vector3(-86f, 0, -7f); p.pD = new Vector3(-86f, 0, 7f); p.cE = new Vector3(74f + Mathf.Sin(t * 2.1f) * 9f, 0, 0); p.cD = new Vector3(74f - Mathf.Sin(t * 1.7f) * 9f, 0, 0);
            if (gesto < 0) { p.bE = new Vector3(-24f, 0, -10f); p.bD = new Vector3(-24f, 0, 10f); p.aE = new Vector3(-38f, 0, 8f); p.aD = new Vector3(-38f, 0, -8f); }
            Por(p, false, assento + L1 * 0.36f - (L1 + L2), 1f);
        }

        // de pé a fazer uma coisa: 3 a jogar (mãos à frente), 4 a festejar
        public void Fazer(int acao, float dt)
        {
            if (rig == null) return; if (acao == 2) { Dancar(); return; } PararDanca(); wAnda = Mathf.MoveTowards(wAnda, 0f, dt * 5f); gesto = -1; float t = Time.time + id * 0.7f; var p = Parado(dt);
            if (acao == 3)
            {
                float a = Mathf.Sin(t * 9f), b = Mathf.Cos(t * 11f), tenso = Mathf.Sin(t * 0.9f);
                p.bE = new Vector3(-36f + a * 5f, 10f, -8f); p.bD = new Vector3(-36f + b * 5f, -10f, 8f); p.aE = new Vector3(-52f + a * 9f, 0, 0); p.aD = new Vector3(-52f + b * 9f, 0, 0);
                p.tr = new Vector3(9f + tenso * 4f, a * 2f, tenso * 6f); p.cab = new Vector3(4f, 0, -tenso * 7f); p.pE = new Vector3(-14f, 0, -7f); p.pD = new Vector3(-14f, 0, 7f); p.cE = p.cD = new Vector3(24f + tenso * 6f, 0, 0);
            }
            else if (acao == 4)
            {
                float k = Mathf.Repeat(t * 1.5f, 1f), h = k < 0.62f ? Mathf.Sin(k / 0.62f * Mathf.PI) : 0f, ag = k >= 0.62f ? Mathf.Sin((k - 0.62f) / 0.38f * Mathf.PI) : 0f;
                p.des = new Vector3(0, h * 0.3f, 0); p.pE = new Vector3(-20f * h - 34f * ag, 0, -5f - 9f * h); p.pD = new Vector3(-8f * h - 34f * ag, 0, 5f + 9f * h); p.cE = new Vector3(46f * h + 64f * ag, 0, 0); p.cD = new Vector3(30f * h + 64f * ag, 0, 0);
                p.bE = new Vector3(0, 0, -138f + 34f * ag); p.bD = new Vector3(0, 0, 138f - 34f * ag); p.aE = new Vector3(0, 0, -18f - 26f * ag); p.aD = new Vector3(0, 0, 18f + 26f * ag); p.tr = new Vector3(-6f * h + 13f * ag, Mathf.Sin(t * 2f) * 9f, 0); p.cab = new Vector3(-9f, 0, 0);
            }
            Por(p, true, 0f, 1f);
        }

        // cada uma dança uma dança do jogo, com o corpo todo (as mesmas dos emotes)
        static readonly int[] Festa = { 0, 1, 3, 5, 6, 7, 8, 9, 10, 11, 13 };
        void Dancar()
        {
            if (danca != null) return; Limpar(); corpo.localPosition = p0; corpo.localRotation = qCorpo; danca = gameObject.AddComponent<ITMEmote>(); danca.emote = Festa[Random.Range(0, Festa.Length)];
        }
        public void PararDanca() { if (danca == null) return; DestroyImmediate(danca); danca = null; Limpar(); corpo.localPosition = p0; corpo.localRotation = qCorpo; }
        void Limpar() { Por(new P(), false, 0f, 1f); }

        void Por(P p, bool chao, float y, float w)
        {
            p.bE.z -= abrir; p.bD.z += abrir;
            Ap(rig.tronco, qTr, p.tr); Ap(rig.cabeca, qCab, p.cab); Ap(rig.bracoE, qBE, p.bE); Ap(rig.bracoD, qBD, p.bD); Ap(rig.antebracoE, qAE, p.aE); Ap(rig.antebracoD, qAD, p.aD);
            Ap(rig.pernaE, qPE, p.pE); Ap(rig.pernaD, qPD, p.pD); Ap(rig.canelaE, qCE, p.cE); Ap(rig.canelaD, qCD, p.cD);
            Ap(rig.cauda, qCauda, new Vector3(Mathf.Sin(Time.time * 2.3f) * 4f, -p.corpo.y * 2.2f + Mathf.Sin(Time.time * 1.7f + id) * 9f, 0));
            if (chao) y = (-Mathf.Min(Baixo(p.pE.x, p.cE.x), Baixo(p.pD.x, p.cD.x)) - (L1 + L2)) * w;
            corpo.localRotation = qCorpo * Quaternion.Euler(p.corpo); corpo.localPosition = p0 + qCorpo * new Vector3(p.des.x, 0f, p.des.z) + Vector3.up * (y + p.des.y);
        }
        // altura do ponto mais baixo do pé em relação à anca (bico e calcanhar)
        float Baixo(float coxa, float joelho)
        {
            if (rig.canelaD == null) joelho = 0f;
            float a = -coxa * Mathf.Deg2Rad, b = (-coxa - joelho) * Mathf.Deg2Rad, y = -L1 * Mathf.Cos(a) - L2 * Mathf.Cos(b), s = Mathf.Sin(b), k = L1 + L2;
            return Mathf.Min(y + s * k * 0.30f, y - s * k * 0.13f);
        }
    }

    // o chão do galpão em quadrados de 0,4 m: os que têm móvel, parede ou máquina ficam proibidos. Quem anda procura o caminho por
    // aqui (já ninguém atravessa sofás) e os sítios das ações são puxados para o lugar livre mais perto.
    public static class ITMGalpaoCaminho
    {
        const float C = 0.4f, X0 = -24f, Z0 = -16f; const int NX = 122, NZ = 150;
        static bool[] mau; static int feito = -1, pedido; static readonly Collider[] toca = new Collider[24];
        public static void Sujar() { mau = null; pedido = Time.frameCount; }
        static bool Tapado(Vector3 p, float r)
        {
            int n = Physics.OverlapCapsuleNonAlloc(p + Vector3.up * (0.22f + r), p + Vector3.up * 1.25f, r, toca, ~0, QueryTriggerInteraction.Ignore);
            for (int i = 0; i < n; i++) { var c = toca[i]; if (c is CharacterController || c.GetComponentInParent<ITMGalpaoNPC>() != null || c.name == "Jogador") continue; return true; }
            return false;
        }
        static bool Pronto()
        {
            if (mau != null) return true; if (Time.frameCount < pedido + 2) return false;    // os móveis antigos só desaparecem no fotograma seguinte
            Physics.SyncTransforms(); mau = new bool[NX * NZ]; feito = Time.frameCount;
            for (int z = 0; z < NZ; z++) for (int x = 0; x < NX; x++) mau[z * NX + x] = Tapado(new Vector3(X0 + x * C, 0f, Z0 + z * C), 0.26f) || !Physics.Raycast(new Vector3(X0 + x * C, 0.6f, Z0 + z * C), Vector3.down, 1.6f, ~0, QueryTriggerInteraction.Ignore);
            return true;
        }
        static int Ix(Vector3 p) { return Mathf.Clamp(Mathf.RoundToInt((p.z - Z0) / C), 0, NZ - 1) * NX + Mathf.Clamp(Mathf.RoundToInt((p.x - X0) / C), 0, NX - 1); }
        static Vector3 Pos(int i) { return new Vector3(X0 + (i % NX) * C, 0f, Z0 + (i / NX) * C); }
        // o sítio livre mais perto de p (até 2 m); falso se não houver
        public static bool Livre(ref Vector3 p)
        {
            if (!Pronto()) return true; if (!mau[Ix(p)] && !Tapado(new Vector3(p.x, 0f, p.z), 0.24f)) return true;
            int c = Ix(p), cx = c % NX, cz = c / NX, m = -1; float melhor = 1e9f;
            for (int z = -5; z <= 5; z++) for (int x = -5; x <= 5; x++) { int a = cx + x, b = cz + z; if (a < 0 || b < 0 || a >= NX || b >= NZ || mau[b * NX + a]) continue; float d = (Pos(b * NX + a) - new Vector3(p.x, 0, p.z)).sqrMagnitude; if (d < melhor) { melhor = d; m = b * NX + a; } }
            if (m < 0) return false; var q = Pos(m); p = new Vector3(q.x, p.y, q.z); return true;
        }
        static readonly int[] DX = { 1, -1, 0, 0, 1, 1, -1, -1 }, DZ = { 0, 0, 1, -1, 1, -1, 1, -1 };
        static float[] custo; static int[] veio;
        public static bool Achar(Vector3 de, Vector3 para, List<Vector3> cam)
        {
            cam.Clear(); if (!Pronto()) return false; Vector3 a0 = de, b0 = para; if (!Livre(ref a0) || !Livre(ref b0)) return false;
            int a = Ix(a0), b = Ix(b0); if (mau[a] || mau[b]) return false; if (custo == null) { custo = new float[NX * NZ]; veio = new int[NX * NZ]; }
            for (int i = 0; i < custo.Length; i++) custo[i] = 1e9f;
            var fila = new SortedSet<KeyValuePair<float, int>>(Comparer<KeyValuePair<float, int>>.Create((x, y) => x.Key != y.Key ? x.Key.CompareTo(y.Key) : x.Value.CompareTo(y.Value)));
            custo[a] = 0f; veio[a] = -1; fila.Add(new KeyValuePair<float, int>(0f, a)); int bx = b % NX, bz = b / NX;
            while (fila.Count > 0)
            {
                var n = fila.Min; fila.Remove(n); int c = n.Value; if (c == b) break; int cx = c % NX, cz = c / NX;
                for (int k = 0; k < 8; k++)
                {
                    int x = cx + DX[k], z = cz + DZ[k]; if (x < 0 || z < 0 || x >= NX || z >= NZ) continue; int i = z * NX + x; if (mau[i]) continue;
                    if (k > 3 && (mau[cz * NX + x] || mau[z * NX + cx])) continue;   // não corta cantos de móveis
                    float g = custo[c] + (k > 3 ? 1.414f : 1f); if (g >= custo[i] - 0.001f) continue; custo[i] = g; veio[i] = c; fila.Add(new KeyValuePair<float, int>(g + Mathf.Sqrt((x - bx) * (x - bx) + (z - bz) * (z - bz)), i));
                }
            }
            if (custo[b] > 1e8f) return false;
            for (int i = b; i >= 0; i = veio[i]) cam.Add(Pos(i)); cam.Reverse();
            // tira os pontos do meio quando dá para ir a direito
            for (int i = 0; i + 2 < cam.Count;) { if (Direito(cam[i], cam[i + 2])) cam.RemoveAt(i + 1); else i++; }
            return true;
        }
        static bool Direito(Vector3 a, Vector3 b) { int n = Mathf.CeilToInt((b - a).magnitude / 0.2f); for (int i = 1; i < n; i++) if (mau[Ix(Vector3.Lerp(a, b, i / (float)n))]) return false; return true; }

        // altura do móvel (a malha verdadeira) por baixo de um ponto do mundo; -1 = nada
        public static float Topo(Transform movel, Vector3 p, float teto)
        {
            float melhor = -1f; if (movel == null) return melhor;
            foreach (var mf in movel.GetComponentsInChildren<MeshFilter>())
            {
                var m = mf.sharedMesh; if (m == null || !m.isReadable) continue; var r = mf.GetComponent<Renderer>(); if (r == null) continue; var bb = r.bounds; if (p.x < bb.min.x || p.x > bb.max.x || p.z < bb.min.z || p.z > bb.max.z) continue;
                Vector3[] v; int[] t; if (!malhas.TryGetValue(m, out v)) { malhas[m] = v = m.vertices; tris[m] = m.triangles; } t = tris[m]; var M = mf.transform.localToWorldMatrix;
                var w = new Vector3[v.Length]; for (int i = 0; i < w.Length; i++) w[i] = M.MultiplyPoint3x4(v[i]);
                for (int i = 0; i + 2 < t.Length; i += 3)
                {
                    Vector3 a = w[t[i]], b = w[t[i + 1]], c = w[t[i + 2]]; float d = (b.z - c.z) * (a.x - c.x) + (c.x - b.x) * (a.z - c.z); if (Mathf.Abs(d) < 1e-8f) continue;
                    float u = ((b.z - c.z) * (p.x - c.x) + (c.x - b.x) * (p.z - c.z)) / d, s = ((c.z - a.z) * (p.x - c.x) + (a.x - c.x) * (p.z - c.z)) / d; if (u < 0f || s < 0f || u + s > 1f) continue;
                    float y = u * a.y + s * b.y + (1f - u - s) * c.y; if (y < teto && y > melhor) melhor = y;
                }
            }
            return melhor;
        }
        static readonly Dictionary<Mesh, Vector3[]> malhas = new Dictionary<Mesh, Vector3[]>(); static readonly Dictionary<Mesh, int[]> tris = new Dictionary<Mesh, int[]>();

        // onde alguém se senta: procura a borda da frente do assento e põe a anca 0,20 m para dentro (os joelhos caem para fora do móvel)
        public static void Assento(Transform movel, ref Vector3 p, Vector3 frente, float chao, out float altura)
        {
            frente.y = 0f; frente.Normalize(); float a0 = Topo(movel, new Vector3(p.x, 0, p.z), chao + 0.75f); altura = 0.42f; if (a0 < chao + 0.15f) return; altura = a0 - chao;
            float d = 0f; while (d < 1f && Topo(movel, p + frente * (d + 0.05f), chao + 0.75f) > a0 - 0.12f) d += 0.05f;
            var q = p + frente * (d - 0.20f); float h = Topo(movel, q, chao + 0.75f); if (h > chao + 0.15f) altura = h - chao; p = new Vector3(q.x, p.y, q.z);
        }
    }
}
