using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace ITMJogo
{
    // 22/12 (noite): DANÇAS COM VIDA. Coreografadas em Python (Ferramentas/remake/dancas/danca.py) com os pés e as mãos presos a alvos: os joelhos e
    // os cotovelos dobram sozinhos, a bacia mexe-se e os pés assentam no chão. O ficheiro dancas.bytes traz 30 poses por segundo de cada dança.
    // Ficaram as antigas 67, PASSINHO DO JAMAL e GLITCH.
    public partial class ITMEmote
    {
        class Clipe { public int n; public float dur; public Vector3[] pos; public Quaternion[] q; }   // q: 11 por pose (raiz + 10 ossos)
        static Dictionary<int, Clipe> clipes;
        const int OssosD = 11;

        static void LerDancas()
        {
            clipes = new Dictionary<int, Clipe>();
            var ta = Resources.Load<TextAsset>("ITM_Teste/dancas"); if (ta == null) return;
            using (var r = new BinaryReader(new MemoryStream(ta.bytes)))
            {
                r.ReadBytes(4); int nd = r.ReadInt32();
                for (int d = 0; d < nd; d++)
                {
                    int id = r.ReadInt32(); var c = new Clipe { n = r.ReadInt32(), dur = r.ReadSingle() }; c.pos = new Vector3[c.n]; c.q = new Quaternion[c.n * OssosD];
                    for (int i = 0; i < c.n; i++)
                    {
                        c.pos[i] = new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle());
                        for (int k = 0; k < OssosD; k++) c.q[i * OssosD + k] = new Quaternion(r.ReadInt16() / 32767f, r.ReadInt16() / 32767f, r.ReadInt16() / 32767f, r.ReadInt16() / 32767f);
                    }
                    clipes[id] = c;
                }
            }
        }

        // devolve verdadeiro se este emote é uma dança do ficheiro (e já a aplicou)
        bool AplicarDanca(int e, float tempo)
        {
            if (clipes == null) LerDancas();
            Clipe c; if (rig == null || rig.plano || !clipes.TryGetValue(e, out c)) return false;
            float x = Mathf.Repeat(tempo, c.dur) / c.dur * c.n; int a = Mathf.FloorToInt(x) % c.n, b = (a + 1) % c.n; float u = x - Mathf.Floor(x);
            System.Func<int, Quaternion> q = k => Quaternion.Slerp(c.q[a * OssosD + k], c.q[b * OssosD + k], u);
            raiz.localRotation = qRaiz * q(0);
            raiz.localPosition = pos0 + qRaiz * Vector3.Lerp(c.pos[a], c.pos[b], u) * raiz.localScale.y;
            if (rig.tronco) rig.tronco.localRotation = qTr * q(1); if (rig.cabeca) rig.cabeca.localRotation = qCab * q(2);
            Braco(rig.bracoE, qBE * q(3), -1f); if (rig.antebracoE) rig.antebracoE.localRotation = qAE * q(4);
            Braco(rig.bracoD, qBD * q(5), 1f); if (rig.antebracoD) rig.antebracoD.localRotation = qAD * q(6);
            if (rig.pernaE) rig.pernaE.localRotation = qPE * q(7); if (rig.canelaE) rig.canelaE.localRotation = qCE * q(8);
            if (rig.pernaD) rig.pernaD.localRotation = qPD * q(9); if (rig.canelaD) rig.canelaD.localRotation = qCD * q(10);
            return true;
        }

        // corpos largos: o braço que está para baixo abre só o que falta para não entrar no corpo
        void Braco(Transform o, Quaternion r, float lado)
        {
            if (o == null) return;
            if (abrir > 0f) r = Quaternion.AngleAxis(lado * abrir * Mathf.Clamp01(0.35f - (r * Vector3.down).y), Vector3.forward) * r;
            o.localRotation = r;
        }

        // ------------------------------------------------------------------ nada entra no chão (menos o GLITCH, que é de propósito)
        Vector3[] solaE, solaD; Vector3 chao0, cima; bool medido;
        void MedirChao()
        {
            medido = true; cima = raiz.parent != null ? raiz.parent.up : Vector3.up; chao0 = raiz.position;
            if (rig == null || rig.plano || rig.canelaE == null || rig.canelaD == null) return;
            solaE = Sola(rig.canelaE); solaD = Sola(rig.canelaD);
        }
        Vector3[] Sola(Transform canela)
        {
            var c = raiz.InverseTransformPoint(canela.position); var s = new Vector3[4];
            for (int i = 0; i < 4; i++) s[i] = canela.InverseTransformPoint(raiz.TransformPoint(new Vector3(c.x + ((i & 1) == 0 ? -0.08f : 0.08f), 0f, c.z + ((i & 2) == 0 ? -0.11f : 0.2f))));
            return s;
        }
        void SubirAoChao()
        {
            if (!medido || solaE == null) return;
            float min = 0f, esc = raiz.lossyScale.y;
            foreach (var p in solaE) min = Mathf.Min(min, Vector3.Dot(rig.canelaE.TransformPoint(p) - chao0, cima));
            foreach (var p in solaD) min = Mathf.Min(min, Vector3.Dot(rig.canelaD.TransformPoint(p) - chao0, cima));
            if (rig.cabeca) min = Mathf.Min(min, Vector3.Dot(rig.cabeca.TransformPoint(new Vector3(0f, 0.36f, 0f)) - chao0, cima) - 0.36f * esc);
            if (min < -0.012f * esc) raiz.position += cima * (-min - 0.012f * esc);
        }
    }
}
