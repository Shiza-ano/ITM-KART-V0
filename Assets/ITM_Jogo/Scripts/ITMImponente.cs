// GERADO por Ferramentas/imponente.py — não editar à mão.
// v0.9q ESPECTRO IMPONENTE: peças novas por cima do modelo (asas, ombreiras, lâminas, coroa, halo, capa, núcleo).
using System.Collections.Generic;
using ITMPersonagens;
using UnityEngine;

namespace ITMJogo
{
    public static class ITMImponente
    {
        public static void Montar(GameObject go)
        {
            if (go == null || go.transform.Find("ImpFeito") != null) return;
            new GameObject("ImpFeito").transform.SetParent(go.transform, false);
            var ossos = new Dictionary<string, Transform>();
            foreach (var t in go.GetComponentsInChildren<Transform>(true)) if (!ossos.ContainsKey(t.name)) ossos[t.name] = t;
            System.Action<string, string, Forma, float, float, float, float, float, float, float, float, float, string, float> P = (o, n, fo, px, py, pz, rx, ry, rz, sx, sy, sz, m, pa) =>
            {
                Transform pai; if (!ossos.TryGetValue(o, out pai)) return;
                ITMKit.Parte(pai, n, fo, px, py, pz, rx, ry, rz, sx, sy, sz, m, pa);
            };
            P("Tronco", "ImpNucleo", Forma.Esfera, 0f, 0.23f, 0.2f, 0f, 0f, 0f, 0.17f, 0.17f, 0.1f, "imp_nucleo", 0f);
            P("Tronco", "ImpNucleoAnel", Forma.Cilindro, 0f, 0.23f, 0.19f, 90f, 0f, 0f, 0.3f, 0.008f, 0.3f, "imp_brilho", 0f);
            P("Tronco", "ImpAsa0E", Forma.Cone, -0.12f, 0.3f, -0.24f, -30f, 0f, 16f, 0.3f, 1.2f, 0.035f, "imp_obsidiana", 0f);
            P("Tronco", "ImpAsaLuz0E", Forma.Cone, -0.12f, 0.3f, -0.235f, -28f, 0f, 16f, 0.06f, 1.128f, 0.04f, "imp_brilho", 0f);
            P("Tronco", "ImpAsa1E", Forma.Cone, -0.12f, 0.26f, -0.24f, -30f, 0f, 37f, 0.3f, 1f, 0.035f, "imp_obsidiana", 0f);
            P("Tronco", "ImpAsaLuz1E", Forma.Cone, -0.12f, 0.26f, -0.235f, -28f, 0f, 37f, 0.06f, 0.94f, 0.04f, "imp_brilho", 0f);
            P("Tronco", "ImpAsa2E", Forma.Cone, -0.12f, 0.22f, -0.24f, -30f, 0f, 58f, 0.3f, 0.8f, 0.035f, "imp_obsidiana", 0f);
            P("Tronco", "ImpAsaLuz2E", Forma.Cone, -0.12f, 0.22f, -0.235f, -28f, 0f, 58f, 0.06f, 0.752f, 0.04f, "imp_brilho", 0f);
            P("Tronco", "ImpAsaRaizE", Forma.Esfera, -0.12f, 0.3f, -0.24f, 0f, 0f, 0f, 0.14f, 0.14f, 0.1f, "imp_obsidiana", 0f);
            P("Tronco", "ImpAsa0D", Forma.Cone, 0.12f, 0.3f, -0.24f, -30f, 0f, -16f, 0.3f, 1.2f, 0.035f, "imp_obsidiana", 0f);
            P("Tronco", "ImpAsaLuz0D", Forma.Cone, 0.12f, 0.3f, -0.235f, -28f, 0f, -16f, 0.06f, 1.128f, 0.04f, "imp_brilho", 0f);
            P("Tronco", "ImpAsa1D", Forma.Cone, 0.12f, 0.26f, -0.24f, -30f, 0f, -37f, 0.3f, 1f, 0.035f, "imp_obsidiana", 0f);
            P("Tronco", "ImpAsaLuz1D", Forma.Cone, 0.12f, 0.26f, -0.235f, -28f, 0f, -37f, 0.06f, 0.94f, 0.04f, "imp_brilho", 0f);
            P("Tronco", "ImpAsa2D", Forma.Cone, 0.12f, 0.22f, -0.24f, -30f, 0f, -58f, 0.3f, 0.8f, 0.035f, "imp_obsidiana", 0f);
            P("Tronco", "ImpAsaLuz2D", Forma.Cone, 0.12f, 0.22f, -0.235f, -28f, 0f, -58f, 0.06f, 0.752f, 0.04f, "imp_brilho", 0f);
            P("Tronco", "ImpAsaRaizD", Forma.Esfera, 0.12f, 0.3f, -0.24f, 0f, 0f, 0f, 0.14f, 0.14f, 0.1f, "imp_obsidiana", 0f);
            P("Tronco", "ImpCapa", Forma.CaixaRedonda, 0f, -0.2f, -0.27f, 6f, 0f, 0f, 0.72f, 1.1f, 0.04f, "imp_capa", 0.3f);
            P("Tronco", "ImpCapaLuz", Forma.CaixaRedonda, 0f, -0.68f, -0.31f, 6f, 0f, 0f, 0.7f, 0.025f, 0.035f, "imp_brilho", 0.5f);
            P("Tronco", "ImpCapaPonta0", Forma.Cone, -0.3f, -0.72f, -0.32f, 186f, 0f, 0f, 0.11f, 0.2f, 0.035f, "imp_capa", 0f);
            P("Tronco", "ImpCapaPonta1", Forma.Cone, -0.2f, -0.72f, -0.32f, 186f, 0f, 0f, 0.11f, 0.3f, 0.035f, "imp_capa", 0f);
            P("Tronco", "ImpCapaPonta2", Forma.Cone, -0.1f, -0.72f, -0.32f, 186f, 0f, 0f, 0.11f, 0.2f, 0.035f, "imp_capa", 0f);
            P("Tronco", "ImpCapaPonta3", Forma.Cone, 0f, -0.72f, -0.32f, 186f, 0f, 0f, 0.11f, 0.3f, 0.035f, "imp_capa", 0f);
            P("Tronco", "ImpCapaPonta4", Forma.Cone, 0.1f, -0.72f, -0.32f, 186f, 0f, 0f, 0.11f, 0.2f, 0.035f, "imp_capa", 0f);
            P("Tronco", "ImpCapaPonta5", Forma.Cone, 0.2f, -0.72f, -0.32f, 186f, 0f, 0f, 0.11f, 0.3f, 0.035f, "imp_capa", 0f);
            P("Tronco", "ImpCapaPonta6", Forma.Cone, 0.3f, -0.72f, -0.32f, 186f, 0f, 0f, 0.11f, 0.2f, 0.035f, "imp_capa", 0f);
            P("Tronco", "ImpGola0", Forma.Cone, -0.2f, 0.4f, -0.13f, -35f, 0f, 32f, 0.07f, 0.18f, 0.07f, "imp_obsidiana", 0f);
            P("Tronco", "ImpGola1", Forma.Cone, -0.1f, 0.4f, -0.13f, -35f, 0f, 16f, 0.07f, 0.22f, 0.07f, "imp_obsidiana", 0f);
            P("Tronco", "ImpGola2", Forma.Cone, 0f, 0.4f, -0.13f, -35f, 0f, 0f, 0.07f, 0.26f, 0.07f, "imp_obsidiana", 0f);
            P("Tronco", "ImpGola3", Forma.Cone, 0.1f, 0.4f, -0.13f, -35f, 0f, -16f, 0.07f, 0.22f, 0.07f, "imp_obsidiana", 0f);
            P("Tronco", "ImpGola4", Forma.Cone, 0.2f, 0.4f, -0.13f, -35f, 0f, -32f, 0.07f, 0.18f, 0.07f, "imp_obsidiana", 0f);
            P("Cabeca", "ImpCoroaAnel", Forma.Cilindro, 0f, 0.86f, 0f, 0f, 0f, 0f, 0.52f, 0.015f, 0.46f, "imp_brilho", 0f);
            P("Cabeca", "ImpCoroa0", Forma.Cone, -0.238f, 0.87f, 0.0412f, 0f, 0f, 18f, 0.07f, 0.19f, 0.07f, "imp_cristal", 0f);
            P("Cabeca", "ImpCoroa1", Forma.Cone, -0.1862f, 0.87f, 0.1135f, 0f, 0f, 12f, 0.07f, 0.24f, 0.07f, "imp_cristal", 0f);
            P("Cabeca", "ImpCoroa2", Forma.Cone, -0.1019f, 0.87f, 0.1626f, 0f, 0f, 6f, 0.07f, 0.29f, 0.07f, "imp_cristal", 0f);
            P("Cabeca", "ImpCoroa3", Forma.Cone, 0f, 0.87f, 0.18f, 0f, 0f, 0f, 0.07f, 0.34f, 0.07f, "imp_cristal", 0f);
            P("Cabeca", "ImpCoroa4", Forma.Cone, 0.1019f, 0.87f, 0.1626f, 0f, 0f, -6f, 0.07f, 0.29f, 0.07f, "imp_cristal", 0f);
            P("Cabeca", "ImpCoroa5", Forma.Cone, 0.1862f, 0.87f, 0.1135f, 0f, 0f, -12f, 0.07f, 0.24f, 0.07f, "imp_cristal", 0f);
            P("Cabeca", "ImpCoroa6", Forma.Cone, 0.238f, 0.87f, 0.0412f, 0f, 0f, -18f, 0.07f, 0.19f, 0.07f, "imp_cristal", 0f);
            P("Cabeca", "ImpHalo0", Forma.Esfera, 0.55f, 0.45f, -0.34f, 0f, 0f, 0f, 0.07f, 0.07f, 0.04f, "imp_brilho", 0f);
            P("Cabeca", "ImpHalo1", Forma.Esfera, 0.4763f, 0.725f, -0.34f, 0f, 0f, 0f, 0.07f, 0.07f, 0.04f, "imp_brilho", 0f);
            P("Cabeca", "ImpHalo2", Forma.Esfera, 0.275f, 0.9263f, -0.34f, 0f, 0f, 0f, 0.07f, 0.07f, 0.04f, "imp_brilho", 0f);
            P("Cabeca", "ImpHalo3", Forma.Esfera, 0f, 1f, -0.34f, 0f, 0f, 0f, 0.07f, 0.07f, 0.04f, "imp_brilho", 0f);
            P("Cabeca", "ImpHalo4", Forma.Esfera, -0.275f, 0.9263f, -0.34f, 0f, 0f, 0f, 0.07f, 0.07f, 0.04f, "imp_brilho", 0f);
            P("Cabeca", "ImpHalo5", Forma.Esfera, -0.4763f, 0.725f, -0.34f, 0f, 0f, 0f, 0.07f, 0.07f, 0.04f, "imp_brilho", 0f);
            P("Cabeca", "ImpHalo6", Forma.Esfera, -0.55f, 0.45f, -0.34f, 0f, 0f, 0f, 0.07f, 0.07f, 0.04f, "imp_brilho", 0f);
            P("Cabeca", "ImpHalo7", Forma.Esfera, -0.4763f, 0.175f, -0.34f, 0f, 0f, 0f, 0.07f, 0.07f, 0.04f, "imp_brilho", 0f);
            P("Cabeca", "ImpHalo8", Forma.Esfera, -0.275f, -0.0263f, -0.34f, 0f, 0f, 0f, 0.07f, 0.07f, 0.04f, "imp_brilho", 0f);
            P("Cabeca", "ImpHalo9", Forma.Esfera, 0f, -0.1f, -0.34f, 0f, 0f, 0f, 0.07f, 0.07f, 0.04f, "imp_brilho", 0f);
            P("Cabeca", "ImpHalo10", Forma.Esfera, 0.275f, -0.0263f, -0.34f, 0f, 0f, 0f, 0.07f, 0.07f, 0.04f, "imp_brilho", 0f);
            P("Cabeca", "ImpHalo11", Forma.Esfera, 0.4763f, 0.175f, -0.34f, 0f, 0f, 0f, 0.07f, 0.07f, 0.04f, "imp_brilho", 0f);
            P("Cabeca", "ImpOlho3", Forma.Esfera, 0f, 0.49f, 0.335f, 0f, 0f, 0f, 0.07f, 0.1f, 0.03f, "imp_nucleo", 0f);
            P("BracoE", "ImpOmbreiraE", Forma.Esfera, -0.04f, 0.04f, 0f, 0f, 0f, 0f, 0.36f, 0.27f, 0.36f, "imp_obsidiana", 0f);
            P("BracoE", "ImpOmbreiraLuzE", Forma.Cilindro, -0.04f, -0.03f, 0f, 0f, 0f, 0f, 0.37f, 0.012f, 0.37f, "imp_brilho", 0f);
            P("BracoE", "ImpOmbroEsp0E", Forma.Cone, -0.1f, 0.1f, -0.11f, 0f, 0f, 18f, 0.075f, 0.32f, 0.075f, "imp_obsidiana", 0f);
            P("BracoE", "ImpOmbroEsp1E", Forma.Cone, -0.1f, 0.1f, -0.035f, 0f, 0f, 30f, 0.075f, 0.27f, 0.075f, "imp_obsidiana", 0f);
            P("BracoE", "ImpOmbroEsp2E", Forma.Cone, -0.1f, 0.1f, 0.04f, 0f, 0f, 42f, 0.075f, 0.22f, 0.075f, "imp_obsidiana", 0f);
            P("BracoE", "ImpOmbroEsp3E", Forma.Cone, -0.1f, 0.1f, 0.115f, 0f, 0f, 54f, 0.075f, 0.17f, 0.075f, "imp_obsidiana", 0f);
            P("AntebracoE", "ImpManoplaE", Forma.Cilindro, 0f, -0.08f, 0f, 0f, 0f, 0f, 0.21f, 0.07f, 0.21f, "imp_obsidiana", 0f);
            P("AntebracoE", "ImpLaminaE", Forma.Cone, -0.1f, -0.02f, 0f, 0f, 0f, 172f, 0.07f, 0.46f, 0.025f, "imp_cristal", 0f);
            P("BracoD", "ImpOmbreiraD", Forma.Esfera, 0.04f, 0.04f, 0f, 0f, 0f, 0f, 0.36f, 0.27f, 0.36f, "imp_obsidiana", 0f);
            P("BracoD", "ImpOmbreiraLuzD", Forma.Cilindro, 0.04f, -0.03f, 0f, 0f, 0f, 0f, 0.37f, 0.012f, 0.37f, "imp_brilho", 0f);
            P("BracoD", "ImpOmbroEsp0D", Forma.Cone, 0.1f, 0.1f, -0.11f, 0f, 0f, -18f, 0.075f, 0.32f, 0.075f, "imp_obsidiana", 0f);
            P("BracoD", "ImpOmbroEsp1D", Forma.Cone, 0.1f, 0.1f, -0.035f, 0f, 0f, -30f, 0.075f, 0.27f, 0.075f, "imp_obsidiana", 0f);
            P("BracoD", "ImpOmbroEsp2D", Forma.Cone, 0.1f, 0.1f, 0.04f, 0f, 0f, -42f, 0.075f, 0.22f, 0.075f, "imp_obsidiana", 0f);
            P("BracoD", "ImpOmbroEsp3D", Forma.Cone, 0.1f, 0.1f, 0.115f, 0f, 0f, -54f, 0.075f, 0.17f, 0.075f, "imp_obsidiana", 0f);
            P("AntebracoD", "ImpManoplaD", Forma.Cilindro, 0f, -0.08f, 0f, 0f, 0f, 0f, 0.21f, 0.07f, 0.21f, "imp_obsidiana", 0f);
            P("AntebracoD", "ImpLaminaD", Forma.Cone, 0.1f, -0.02f, 0f, 0f, 0f, 188f, 0.07f, 0.46f, 0.025f, "imp_cristal", 0f);
            P("CanelaE", "ImpJoelhoE", Forma.Cone, 0f, 0f, 0.1f, 70f, 0f, 0f, 0.075f, 0.18f, 0.075f, "imp_cristal", 0f);
            P("CanelaD", "ImpJoelhoD", Forma.Cone, 0f, 0f, 0.1f, 70f, 0f, 0f, 0.075f, 0.18f, 0.075f, "imp_cristal", 0f);
        }
    }
}
