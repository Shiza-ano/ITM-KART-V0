using UnityEngine;

namespace ITMJogo
{
    // v0.8 TESTE · peça de cenário do estilo novo (rochas, árvores, vedações, torre...): carrega a malha de
    // Resources/ITM_Teste/<nome>.bytes ao arrancar, com o material toon. Posta pelo construtor de mapas (tipo "malha").
    public class ITMMalhaTeste : MonoBehaviour
    {
        public string nome;
        public bool colide;
        public Color tinta = Color.white;     // multiplica as cores (variedade)

        static Color Cor(string m)
        {
            switch (m)
            {
                case "madeira": return ITMUI.Hex("b8763c");
                case "madeira_esc": return ITMUI.Hex("7a4a26");
                case "madeira_clara": return ITMUI.Hex("d9a564");
                case "vermelho": return ITMUI.Hex("d0402e");
                case "rocha": return ITMUI.Hex("b9a48a");
                case "rocha_esc": return ITMUI.Hex("8c7a66");
                case "folha": return ITMUI.Hex("5fae3a");
                case "folha_esc": return ITMUI.Hex("3f8a2e");
                case "tronco": return ITMUI.Hex("8a5a34");
                case "palha": return ITMUI.Hex("e8c25a");
                case "metal": return ITMUI.Hex("b8bec8");
                case "corda": return ITMUI.Hex("c9a46a");
                case "relva": return ITMUI.Hex("7cc44a");
                case "flor_r": return ITMUI.Hex("ff5a6a");
                case "flor_a": return ITMUI.Hex("ffd23f");
                case "pano": return ITMUI.Hex("f4f0e6");
                case "azul": return ITMUI.Hex("3a7be0");
                case "preto": return ITMUI.Hex("1b1c22");
                case "terra": return ITMUI.Hex("c08a52");
            }
            return Color.magenta;
        }

        void Awake()
        {
            if (string.IsNullOrEmpty(nome)) return;
            var tom = tinta;
            var go = ITMEstiloNovo.Por(transform, nome, m => ITMEstiloNovo.Toon(Cor(m) * tom, null, 0f, 0.03f, m == "metal" ? 0.6f : 0.1f), gameObject.layer);
            if (go == null || !colide) return;
            var mf = go.GetComponent<MeshFilter>();
            if (mf == null || mf.sharedMesh == null) return;
            var b = mf.sharedMesh.bounds;
            var c = gameObject.AddComponent<BoxCollider>();
            c.center = b.center; c.size = b.size;
        }
    }
}
