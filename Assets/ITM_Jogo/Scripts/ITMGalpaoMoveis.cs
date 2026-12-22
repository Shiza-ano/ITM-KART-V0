using System.Collections.Generic;
using UnityEngine;

namespace ITMJogo
{
    // 22/12/2026 — MOBÍLIA DO GALPÃO modelada (Ferramentas/remake/galpao/moveis.py → Resources/ITM_Teste/gal_*.bytes), em vez de caixas e
    // bolas. Por(...) devolve false se a decoração não tiver modelo (ou faltar o ficheiro): aí o ITMGalpao usa a versão antiga.
    public static class ITMGalpaoMoveis
    {
        static System.Func<string, Material> cores;
        static Material Cor(string nome)
        {
            if (nome.Length > 2 && (nome[1] == '_' || nome.StartsWith("ta_"))) return ITMKitModelo.Mat(nome);   // peças do KIT 5.6
            if (cores == null) cores = ITMEstiloNovo.CoresPaleta(new[] { "2563eb", "ffc93c", "2a2e36", "d8dde5", "itm", "40e0ff" }, false);
            return cores(nome);
        }

        public static Transform Modelo(Transform pai, string nome, Vector3 pos, float yaw = 0f, float escala = 1f, string corpo = null)
        {
            var go = ITMEstiloNovo.Por(pai, "gal_" + nome, m => corpo != null && m == "corpo" ? Cor("cor_" + corpo) : Cor(m), 0);
            if (go == null) return null;
            go.transform.localPosition = pos; go.transform.localRotation = Quaternion.Euler(0f, yaw, 0f); go.transform.localScale = Vector3.one * escala;
            return go.transform;
        }

        static void Caixa(Transform pai, float x, float z, float lx, float alt, float lz)
        {
            var c = new GameObject("Colisor").AddComponent<BoxCollider>(); c.transform.SetParent(pai, false);
            c.transform.localPosition = new Vector3(x, alt / 2f, z); c.size = new Vector3(lx, alt, lz);
        }

        static Light Luz(Transform pai, Vector3 pos, Color cor, float alcance, float intensidade)
        {
            var l = new GameObject("Luz").AddComponent<Light>(); l.transform.SetParent(pai, false); l.transform.localPosition = pos;
            l.type = LightType.Point; l.color = cor; l.range = alcance; l.intensity = intensidade; l.shadows = LightShadows.None; return l;
        }

        // imagem lisa (ecrãs, cartazes, graffiti): sem luz, vê-se dos dois lados
        public static Renderer Imagem(Transform pai, Texture tex, Vector3 pos, float larg, float alt, float yaw, float claro = 1f)
        {
            var g = GameObject.CreatePrimitive(PrimitiveType.Quad); Object.Destroy(g.GetComponent<Collider>());
            g.name = "Imagem"; g.transform.SetParent(pai, false); g.transform.localPosition = pos; g.transform.localRotation = Quaternion.Euler(0f, yaw, 0f); g.transform.localScale = new Vector3(larg, alt, 1f);
            var m = new Material(Shader.Find("Sprites/Default")); m.mainTexture = tex; m.color = new Color(claro, claro, claro, 1f);
            var r = g.GetComponent<Renderer>(); r.sharedMaterial = m; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; return r;
        }

        static Texture2D[] fotos;
        public static Texture2D[] Fotos { get { if (fotos == null || fotos.Length == 0 || fotos[0] == null) fotos = Resources.LoadAll<Texture2D>("ITM_UI/Mapas"); return fotos; } }

        static void Miniatura(Transform pai, int kart)
        {
            var v = new GameObject("MiniKart").transform; v.SetParent(pai, false);
            var dentro = new GameObject("Modelo").transform; dentro.SetParent(v, false); dentro.localScale = Vector3.one * 0.0016f; dentro.localPosition = new Vector3(0f, -0.05f, 0f);
            ITMGaragemTeste.Vitrine(dentro, kart, 5);
        }

        public static bool Por(string id, Transform g, float alturaTeto)
        {
            switch (id)
            {
                case "luzes":
                    if (ITMEstiloNovo.Malha("gal_candeeiro") == null) return false;
                    for (int x = -2; x <= 2; x++)
                        for (int z = -1; z <= 1; z++)
                        {
                            var p = new Vector3(x * 8f, alturaTeto - 2.4f, z * 8f);
                            Modelo(g, "candeeiro", p); Luz(g, p - Vector3.up * 0.7f, new Color(1f, 0.93f, 0.80f), 14f, 1.8f);
                        }
                    return true;
                case "sofa":
                    if (Modelo(g, "sofa", Vector3.zero) == null) return false;
                    Caixa(g, 0f, 0.05f, 3.5f, 0.9f, 1.05f); Caixa(g, 0f, -2.62f, 3.6f, 1.6f, 0.6f); Caixa(g, 0f, -1.18f, 1.2f, 0.4f, 0.55f);
                    if (Fotos.Length > 0) Imagem(g, Fotos[0], new Vector3(0f, 1.33f, -2.6f), 2.62f, 1.46f, 180f).gameObject.AddComponent<ITMGalpaoTV>();
                    Luz(g, new Vector3(0f, 1.4f, -1.9f), new Color(0.55f, 0.75f, 1f), 4.5f, 1.2f);
                    return true;
                case "arcade":
                    if (Modelo(g, "arcade", Vector3.zero) == null) return false;
                    Caixa(g, 0f, 0f, 1f, 2f, 1f); Luz(g, new Vector3(0f, 1.6f, 0.9f), new Color(0.4f, 0.75f, 1f), 3.5f, 1.4f); return true;
                case "jukebox":
                    if (Modelo(g, "jukebox", Vector3.zero) == null) return false;
                    Caixa(g, 0f, 0f, 1.15f, 1.7f, 0.7f); Luz(g, new Vector3(0f, 1.2f, 0.9f), new Color(1f, 0.6f, 0.25f), 4f, 1.6f).gameObject.AddComponent<ITMGalpaoCores>(); return true;
                case "pingue":
                    if (Modelo(g, "pingue", Vector3.zero) == null) return false;
                    Caixa(g, 0f, 0f, 1.55f, 0.8f, 2.75f);
                    var bola = GameObject.CreatePrimitive(PrimitiveType.Sphere); Object.Destroy(bola.GetComponent<Collider>()); bola.transform.SetParent(g, false); bola.transform.localScale = Vector3.one * 0.05f;
                    bola.GetComponent<Renderer>().sharedMaterial = Cor("bico"); bola.AddComponent<ITMGalpaoBola>(); return true;
                case "frigo":
                    if (Modelo(g, "frigo", Vector3.zero) == null) return false;
                    Caixa(g, 0f, 0f, 1.25f, 2f, 0.85f); Luz(g, new Vector3(0f, 1.2f, 1f), new Color(0.8f, 0.95f, 1f), 3.5f, 1.3f); return true;
                case "cafe": if (Modelo(g, "cafe", Vector3.zero) == null) return false; Caixa(g, 0f, 0f, 1.15f, 1f, 0.7f); return true;
                case "bancada":
                    if (Modelo(g, "bancada", Vector3.zero) == null) return false;
                    Caixa(g, 0f, 0f, 3.65f, 1f, 0.95f); Luz(g, new Vector3(-1.3f, 1.35f, -0.2f), new Color(1f, 0.85f, 0.6f), 3f, 1.3f); return true;
                case "trofeus":
                    if (Modelo(g, "trofeus", Vector3.zero) == null) return false;
                    Caixa(g, 0f, 0.12f, 2.6f, 2.9f, 0.55f);
                    int n = Mathf.Clamp(ITMProgresso.Contador("vitorias"), 1, 9);
                    for (int i = 0; i < n; i++) Modelo(g, "taca", new Vector3(-0.83f + (i % 3) * 0.83f, 0.485f + (i / 3) * 0.76f, 0.08f), 0f, i == 0 ? 1.55f : 1.3f);
                    Luz(g, new Vector3(0f, 2.2f, -0.9f), new Color(1f, 0.88f, 0.6f), 3.5f, 1.4f); return true;
                case "posters":
                    if (Fotos.Length == 0) return false;
                    for (int i = 0; i < 6; i++)
                    {
                        float x = -2.9f + (i % 3) * 2.9f, y = i < 3 ? 4.1f : 2.2f; var f = Fotos[(i * 5 + 2) % Fotos.Length];
                        var mold = GameObject.CreatePrimitive(PrimitiveType.Cube); Object.Destroy(mold.GetComponent<Collider>()); mold.transform.SetParent(g, false); mold.transform.localPosition = new Vector3(x, y, 0f); mold.transform.localScale = new Vector3(2.66f, 1.54f, 0.06f); mold.GetComponent<Renderer>().sharedMaterial = Cor("preto");
                        Imagem(g, f, new Vector3(x, y, 0.04f), 2.5f, 1.4f, 180f, 0.92f);
                    }
                    return true;
                case "graffiti":
                    var tg = Resources.Load<Texture2D>("ITM_UI/galpao_graffiti"); if (tg == null) return false;
                    Imagem(g, tg, new Vector3(0f, 2.6f, -0.12f), 9f, 4.5f, 0f, 0.92f); return true;
                case "bandeiras":
                    if (Modelo(g, "bandeira", new Vector3(-1.7f, 0f, 0f), 0f, 1f, "2563eb") == null) return false;
                    Modelo(g, "bandeira", new Vector3(1.2f, 0f, 0f), 0f, 1f, "d8304a"); return true;
                case "plantas":
                    if (ITMEstiloNovo.Malha("gal_planta") == null) return false;
                    foreach (var c in new[] { new Vector3(13f, 0, 13f), new Vector3(-20.5f, 0, 13.5f), new Vector3(13f, 0, -10f), new Vector3(-20.5f, 0, -13.5f), new Vector3(-5.2f, 0, 13.6f), new Vector3(4.4f, 0, 13.9f) }) Modelo(g, "planta", c, c.x * 31f, 1.25f);
                    return true;
                case "bilhar":
                    if (Modelo(g, "bilhar", Vector3.zero) == null) return false;
                    Caixa(g, 0f, 0f, 2f, 0.9f, 3.2f); Luz(g, new Vector3(0f, 2f, 0f), new Color(1f, 0.9f, 0.65f), 4.5f, 1.8f); return true;
                case "podio":
                    if (Modelo(g, "podio", Vector3.zero) == null) return false;
                    Caixa(g, 0f, 0f, 1.6f, 1.2f, 1.45f); Caixa(g, -1.6f, 0f, 1.6f, 0.8f, 1.45f); Caixa(g, 1.6f, 0f, 1.6f, 0.5f, 1.45f);
                    Luz(g, new Vector3(-1.8f, 2.6f, -0.6f), new Color(1f, 0.9f, 0.65f), 6f, 1.8f); Luz(g, new Vector3(1.8f, 2.6f, -0.6f), new Color(1f, 0.9f, 0.65f), 6f, 1.8f); return true;
                case "pista":
                    if (Modelo(g, "pista", Vector3.zero) == null) return false;
                    Caixa(g, 0f, 0f, 4.4f, 0.95f, 2.8f);
                    var carro = new GameObject("Carrinho").transform; carro.SetParent(g, false); carro.localPosition = new Vector3(0f, 0.93f, 0f);
                    Miniatura(carro, 16 % ITMGaragemTeste.Total); Miniatura(carro, 8 % ITMGaragemTeste.Total);
                    carro.gameObject.AddComponent<ITMGalpaoOval>(); return true;
                case "pipocas":
                    if (Modelo(g, "pipocas", Vector3.zero) == null) return false;
                    Caixa(g, 0f, 0f, 0.95f, 1.8f, 0.7f); Luz(g, new Vector3(0f, 1.35f, 0.05f), new Color(1f, 0.85f, 0.5f), 2.6f, 1.6f); return true;
                case "cacifos":
                    if (ITMEstiloNovo.Malha("gal_cacifo") == null) return false;
                    for (int i = 0; i < 8; i++) Modelo(g, "cacifo", new Vector3(-2.8f + i * 0.8f, 0f, 0f));
                    Caixa(g, 0f, 0f, 6.4f, 2f, 0.55f); return true;
                case "dj":
                    if (Modelo(g, "dj", Vector3.zero) == null) return false;
                    Caixa(g, 0f, 0f, 4.4f, 1.1f, 0.9f); Luz(g, new Vector3(0f, 1.6f, -1f), new Color(0.4f, 0.7f, 1f), 5f, 1.6f).gameObject.AddComponent<ITMGalpaoCores>(); return true;
                case "disco":
                    var d = Modelo(g, "disco", new Vector3(0f, alturaTeto - 2.6f, 0f), 0f, 1.25f); if (d == null) return false;
                    d.gameObject.AddComponent<ITMGirar>().grausPorSegundo = 40f;
                    for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++)
                    {
                        var q = GameObject.CreatePrimitive(PrimitiveType.Cube); Object.Destroy(q.GetComponent<Collider>()); q.transform.SetParent(g, false); q.transform.localPosition = new Vector3(-1.5f + i, 0.03f, -1.5f + j); q.transform.localScale = new Vector3(0.94f, 0.06f, 0.94f);
                        var m = new Material(Shader.Find("Sprites/Default")); q.GetComponent<Renderer>().sharedMaterial = m; q.AddComponent<ITMGalpaoMosaico>().fase = (i * 0.21f + j * 0.34f) % 1f;
                    }
                    for (int i = 0; i < 4; i++) Luz(g, new Vector3(Mathf.Cos(i * 1.57f) * 2f, 3f, Mathf.Sin(i * 1.57f) * 2f), Color.HSVToRGB(i * 0.25f, 0.7f, 1f), 6f, 1.6f).gameObject.AddComponent<ITMGalpaoCores>();
                    return true;
                case "kartparede":
                    // o primeiro ITM Kart (o do nível 1, de tábuas) deitado na parede, com placa e luz
                    var k = new GameObject("KartAntigo").transform; k.SetParent(g, false); k.localPosition = new Vector3(0f, 4.4f, 0.55f); k.localRotation = Quaternion.Euler(72f, 0f, 0f);
                    var kd = new GameObject("Modelo").transform; kd.SetParent(k, false); kd.localRotation = Quaternion.Euler(0f, 180f, 0f); kd.localScale = Vector3.one * 0.012f;   // de frente para cima
                    ITMGaragemTeste.Vitrine(kd, 0, 1);
                    var pl = GameObject.CreatePrimitive(PrimitiveType.Cube); Object.Destroy(pl.GetComponent<Collider>()); pl.transform.SetParent(g, false); pl.transform.localPosition = new Vector3(0f, 2.4f, 0.12f); pl.transform.localScale = new Vector3(1.9f, 0.42f, 0.06f); pl.GetComponent<Renderer>().sharedMaterial = Cor("ouro");
                    Luz(g, new Vector3(0f, 5.4f, 2.4f), new Color(1f, 0.9f, 0.7f), 6f, 2f); return true;
            }
            return false;
        }
    }

    // a TV do galpão vai mostrando as pistas
    public class ITMGalpaoTV : MonoBehaviour
    {
        float t; int i; Renderer r;
        void Start() { r = GetComponent<Renderer>(); i = Random.Range(0, 30); t = 0f; }
        void Update()
        {
            t -= Time.deltaTime; if (t > 0f) return;
            t = 4f; var f = ITMGalpaoMoveis.Fotos; if (f.Length == 0 || r == null) return;
            i = (i + 1) % f.Length; r.sharedMaterial.mainTexture = f[i];
        }
    }

    // luz que vai mudando de cor (jukebox, DJ, bola de espelhos)
    public class ITMGalpaoCores : MonoBehaviour
    {
        Light l; float f;
        void Start() { l = GetComponent<Light>(); f = Random.value; }
        void Update() { if (l != null) l.color = Color.HSVToRGB((Time.time * 0.12f + f) % 1f, 0.65f, 1f); }
    }

    // mosaico da pista de dança
    public class ITMGalpaoMosaico : MonoBehaviour
    {
        public float fase; Material m;
        void Start() { m = GetComponent<Renderer>().sharedMaterial; }
        void Update() { if (m != null) m.color = Color.HSVToRGB((fase + Mathf.Floor(Time.time * 2f) * 0.13f) % 1f, 0.75f, 0.55f + 0.45f * Mathf.Abs(Mathf.Sin(Time.time * 3f + fase * 9f))); }
    }

    // bola de pingue-pongue de um lado para o outro (ressalta uma vez de cada lado da rede)
    public class ITMGalpaoBola : MonoBehaviour
    {
        void Update()
        {
            float t = Time.time * 0.9f, k = Mathf.PingPong(t, 1f), z = Mathf.Lerp(-1.25f, 1.25f, k), h = k < 0.75f ? Mathf.Abs(Mathf.Sin(k / 0.75f * Mathf.PI)) * 0.34f : Mathf.Sin((k - 0.75f) / 0.25f * Mathf.PI * 0.5f) * 0.18f;
            if (Mathf.FloorToInt(t) % 2 == 1) { float q = 1f - k; h = q < 0.75f ? Mathf.Abs(Mathf.Sin(q / 0.75f * Mathf.PI)) * 0.34f : Mathf.Sin((q - 0.75f) / 0.25f * Mathf.PI * 0.5f) * 0.18f; }
            transform.localPosition = new Vector3(Mathf.Sin(t * 1.7f) * 0.25f, 0.80f + h, z);
        }
    }
}
