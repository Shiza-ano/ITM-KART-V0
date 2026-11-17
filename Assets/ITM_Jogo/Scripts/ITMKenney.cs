using ITMPersonagens;
using UnityEngine;

namespace ITMJogo
{
    // v0.9t TESTE DO ESTILO KENNEY (pedido: "faz só cinco aleatórios nesse novo estilo do Kenney, que liga e desliga com
    // um comando de admin"): o corpo é o "characterMedium" dos Animated Characters do Kenney (CC0, kenney.nl), com os
    // braços postos para baixo e partido em peças rígidas nas articulações do nosso esqueleto (ITMRig: sentar no kart e
    // emotes funcionam); a roupa e a cara são uma PELE pintada para cada personagem (Ferramentas/kenney/skins.py,
    // a partir das peles CC0 do Kenney). Personagens sorteadas: Mourão, João o Sujo, Hélder, Guna do Porto e Paula.
    // Liga/desliga: CTRL+SHIFT+ALT+N (ITMAdmin). Gerado por Ferramentas/kenney/kn.py + gerar_cs.py.
    public static class ITMKenney
    {
        public static readonly int[] Ids = { 10, 17, 20, 23, 29 };
        public const string Chave = "ITM_EstiloKenney";
        public static bool Ligado { get { return PlayerPrefs.GetInt(Chave, 0) == 1; } }
        public static bool Tem(int id) { return System.Array.IndexOf(Ids, id) >= 0; }

        public static bool Alternar()
        {
            bool on = !Ligado;
            PlayerPrefs.SetInt(Chave, on ? 1 : 0); PlayerPrefs.Save();
            return on;
        }

        static Transform G(Transform pai, string nome, float x, float y, float z)
        {
            var t = new GameObject(nome).transform;
            t.SetParent(pai, false);
            t.localPosition = new Vector3(x, y, z);
            return t;
        }

        static void Parte(Transform pai, string malha, Material mat)
        {
            var go = ITMEstiloNovo.Por(pai, malha, n => mat, 0);
            if (go != null) go.name = malha;
        }

        public static GameObject Criar(int id)
        {
            if (!Tem(id)) return null;
            var tex = Resources.Load<Texture2D>("ITM_Teste/kn_pele_" + id);
            if (tex == null || ITMEstiloNovo.Malha("kn_tronco") == null) return null;
            var mat = ITMEstiloNovo.Toon(Color.white, tex, 0f, 0f, 0.2f, 0.6f);
            var raiz = new GameObject(id < ITMElenco.Ficheiros.Length ? ITMElenco.Ficheiros[id] : "Kenney").transform;
            var anca = G(raiz, "Anca", -0.0001f, 0.5771f, 0.0145f);
            Parte(anca, "kn_anca", mat);
            var tronco = G(raiz, "Tronco", -0.0001f, 0.7268f, 0.0145f);
            Parte(tronco, "kn_tronco", mat);
            var pernae = G(raiz, "PernaE", -0.0938f, 0.6043f, 0.0145f);
            Parte(pernae, "kn_pernae", mat);
            var canelae = G(pernae, "CanelaE", -0.0005f, -0.2446f, 0.0004f);
            Parte(canelae, "kn_canelae", mat);
            var pernad = G(raiz, "PernaD", 0.0936f, 0.6043f, 0.0145f);
            Parte(pernad, "kn_pernad", mat);
            var canelad = G(pernad, "CanelaD", 0.0006f, -0.2446f, 0.0004f);
            Parte(canelad, "kn_canelad", mat);
            var bracoe = G(tronco, "BracoE", -0.1560f, 0.3694f, -0.0068f);
            Parte(bracoe, "kn_bracoe", mat);
            var antebracoe = G(bracoe, "AntebracoE", -0.0415f, -0.2148f, -0.0058f);
            Parte(antebracoe, "kn_antebracoe", mat);
            var bracod = G(tronco, "BracoD", 0.1560f, 0.3694f, -0.0068f);
            Parte(bracod, "kn_bracod", mat);
            var antebracod = G(bracod, "AntebracoD", 0.0415f, -0.2148f, -0.0058f);
            Parte(antebracod, "kn_antebracod", mat);
            var cabeca = G(tronco, "Cabeca", -0.0000f, 0.3996f, -0.0302f);
            Parte(cabeca, "kn_cabeca", mat);
            ITMKit.Rig(raiz, pernae, pernad, bracoe, bracod, cabeca, null, -82f, -58f, false);
            ITMKit.Articulacoes(raiz, antebracoe, antebracod, canelae, canelad, tronco);
            return raiz.gameObject;
        }
    }
}
