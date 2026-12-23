using UnityEngine;

namespace ITMJogo
{
    // 23/12: A RUA DO GALPÃO em 4 estilos (obra "RUA", tecla C): NORMAL (Porto), MECHA (base Team Dino), DESTRUÍDA (depois da guerra) e
    // ESPECTRO (o reino dele). Muda o céu, o nevoeiro, a luz, o chão, as casas, as árvores e o que está nos passeios.
    public partial class ITMGalpaoJogo
    {
        static string Rua { get { return ITMObras.Em(ITMObras.Rua).tipo; } }
        static string CeuRua { get { return Rua == "rua_mecha" ? "rua_mecha" : Rua == "rua_destruida" ? "rua_destruida" : Rua == "rua_espectro" ? "rua_espectro" : "dia"; } }
        static Color NevoaRua { get { return Rua == "rua_mecha" ? new Color(0.36f, 0.56f, 0.68f) : Rua == "rua_destruida" ? new Color(0.90f, 0.52f, 0.30f) : Rua == "rua_espectro" ? new Color(0.46f, 0.20f, 0.60f) : new Color(0.80f, 0.90f, 0.97f); } }

        // chamada no fim do Ambiente()
        void CeuDaRua()
        {
            RenderSettings.fogColor = NevoaRua; RenderSettings.fogStartDistance = Rua == "rua_normal" ? 90f : 60f; RenderSettings.fogEndDistance = Rua == "rua_normal" ? 260f : 210f;
            var t = Resources.Load<Texture2D>("ITM_Teste/ceu_" + CeuRua); var sh = Shader.Find("Skybox/Panoramic"); if (t == null || sh == null) return;
            var m = new Material(sh) { name = "CeuRua" }; m.SetTexture("_MainTex", t); m.SetFloat("_Mapping", 1f); m.SetFloat("_ImageType", 0f); m.SetFloat("_Exposure", 1f); m.SetFloat("_Rotation", 60f); RenderSettings.skybox = m;
            foreach (var c in Camera.allCameras) if (c.targetTexture == null) c.clearFlags = CameraClearFlags.Skybox;
        }

        // cores do pátio: relva, laje, laje 2, alcatrão
        static string[] CoresPatio { get { return Rua == "rua_mecha" ? new[] { "3a424e", "5a6472", "4e5866", "2a3038" } : Rua == "rua_destruida" ? new[] { "5a4a3c", "847a6e", "6c6258", "3a3634" } : Rua == "rua_espectro" ? new[] { "2c1c40", "5a4a72", "4a3a62", "241c34" } : new[] { "7fb060", "e8dfcf", "a69c8a", "787c84" }; } }
        static string TexLaje { get { return Rua == "rua_mecha" ? "k5_painel" : Rua == "rua_destruida" ? "betao" : Rua == "rua_espectro" ? "k5_pedra" : "calcada"; } }
        // chão com textura (UV em metros)
        static void Chao(Transform g, string tex, string cor, Vector3 c, Vector3 s, float metros) { var k = new ITMCaixas(); k.Caixa(Tex("f_" + tex, cor), c, s, metros, 0f, true); k.Fazer(g, "Chao_" + tex, Vector3.zero, 0f); }

        static Bounds Lim(string n) { var d = ITMEstiloNovo.Malha("kr_" + n); return d == null || d.malha == null ? new Bounds(Vector3.zero, Vector3.one * 8f) : d.malha.bounds; }
        // fila de peças encostadas ao longo de x, com a frente (o lado +z do modelo) em zFrente a olhar para trás (-z)
        static void Fila(Transform g, string[] ns, float x0, float x1, float zFrente, float esc, float folga, int sem)
        {
            float x = x0; int n = sem; while (x < x1) { var b = Lim(ns[n % ns.Length]); float w = b.size.x * esc; Peca(g, ns[n % ns.Length], x + w / 2f + b.center.x * esc, 0f, zFrente + b.max.z * esc, 180f, esc); x += w + folga; n++; }
        }
        static void Lado(Transform g, string[] ns, int k, float xFrente, float z0, float z1, float esc, float folga, int sem)
        {
            float z = z0; int n = sem; while (z < z1) { var b = Lim(ns[n % ns.Length]); float w = b.size.x * esc; Peca(g, ns[n % ns.Length], k * (xFrente + b.max.z * esc), 0f, z + w / 2f, k > 0 ? -90f : 90f, esc); z += w + folga; n++; }
        }

        void Bairro(Transform g)
        {
            Peca(g, "gx_fora", 0f, 0f, 0f, 0f); if (Rua == "rua_normal" || Rua == "rua_destruida") Peca(g, "gx_canto", -25.2f, 0f, 20f, 0f, 0.8f);
            string cp = Rua == "rua_mecha" ? "7a8694" : Rua == "rua_destruida" ? "8a8074" : Rua == "rua_espectro" ? "6a5a86" : "dcd4c6", ca = CoresPatio[3];
            // 23/12: passeios e ruas com textura (eram cores lisas)
            Chao(g, TexLaje, cp, new Vector3(0, -0.02f, 46.2f), new Vector3(200f, 0.12f, 2.6f), 3f); Chao(g, TexLaje, cp, new Vector3(0, -0.02f, 57.8f), new Vector3(200f, 0.12f, 2.8f), 3f);
            for (int k = -1; k <= 1; k += 2) { Chao(g, "betao", ca, new Vector3(k * 31f, -0.02f, 10f), new Vector3(6f, 0.1f, 80f), 7f); Chao(g, TexLaje, cp, new Vector3(k * 26.6f, 0f, 10f), new Vector3(2.4f, 0.12f, 80f), 3f); }
            if (Rua == "rua_mecha") RuaMecha(g); else if (Rua == "rua_destruida") RuaDestruida(g); else if (Rua == "rua_espectro") RuaEspectro(g); else RuaNormal(g);
        }

        void RuaNormal(Transform g)
        {
            // rua da frente: casas do Porto e lojas; filas laterais viradas para o pátio
            float x = -86f; int n = 0;
            while (x < 86f) { bool loja = n % 6 == 3; float w = loja ? 9.4f : Largura("kr_pt_casa" + (n * 7 + 2) % 10); Peca(g, loja ? "sp_loja" + (n / 6 % 2 == 0 ? 0 : 3) : "pt_casa" + (n * 7 + 2) % 10, x + w / 2f, 0f, 65.5f, 180f); x += w; n++; }
            for (int k = -1; k <= 1; k += 2) { float z = -28f; int m = 0; while (z < 46f) { string c = "pt_casa" + (m * 3 + (k > 0 ? 1 : 5)) % 10; float w = Largura("kr_" + c); Peca(g, c, k * 40f, 0f, z + w / 2f, k > 0 ? -90f : 90f); z += w; m++; } }
            for (int i = 0; i < 13; i++) Peca(g, "g_vila" + (1 + i % 3), -84f + i * 14f, 0f, 84f + (i % 2) * 5f, 180f);
            // passeio: árvores com copa a sério, canteiros, candeeiros, gente, paragem, esplanada
            string[] av = { "av_rua0", "av_rua2", "av_rua3", "av_rua1" };
            for (int i = 0; i < 12; i++) { float ax = -66f + i * 12f; Peca(g, av[i % 4], ax, 0f, 57.4f, i * 47f, 0.78f + (i % 3) * 0.08f); Peca(g, "av_flores", ax, 0.02f, 57.4f, i * 60f, 0.55f); if (i % 2 == 0) Peca(g, "jm_candeeiro", ax + 6f, 0f, 57.2f, 0f); }
            for (int k = -1; k <= 1; k += 2) for (int i = 0; i < 3; i++) { Peca(g, av[(i + (k > 0 ? 2 : 0)) % 4], k * 26.5f, 0f, 18f + i * 11f, i * 70f, 0.8f); Peca(g, "gt_pe" + i % 3, k * 27f, 0.05f, 23f + i * 10f, i * 80f); Peca(g, "av_sebe", k * 24.2f, 0f, 20f + i * 9f, 90f, 0.9f); }
            for (int i = 0; i < 26; i++) Peca(g, i % 4 == 0 ? "av_arbusto" : "av_tufo", -24f + (i * 7.3f) % 48f, 0f, 48.2f + (i % 3) * 0.12f, i * 53f, i % 4 == 0 ? 0.5f : 0.7f);
            Peca(g, "cg_paragem", 12f, 0f, 58.4f, 180f); Peca(g, "ga_esplanada", -16f, 0.05f, 58f, 0f); Peca(g, "ga_esplanada", -19.5f, 0.05f, 58.4f, 40f);
            foreach (var q in new[] { new Vector3(-9f, 1, 0), new Vector3(3f, 0, 0), new Vector3(20f, 2, 0), new Vector3(-28f, 0, 0), new Vector3(33f, 1, 0) }) Peca(g, "gt_pe" + (int)q.y, q.x, 0.05f, 57.6f, q.x * 20f);
        }

        void RuaMecha(Transform g)
        {
            Fila(g, new[] { "es_hangar", "me_baia", "es_cupula", "es_torre" }, -92f, 92f, 62f, 0.8f, 3f, 0);
            Fila(g, new[] { "cd_predio_b", "cd_predio_c", "cd_predio_a", "cd_predio_d" }, -110f, 110f, 96f, 1f, 5f, 1);
            Lado(g, new[] { "me_contentor", "me_missil", "me_consola", "me_contentor", "me_missil" }, 1, 35f, -26f, 48f, 1.25f, 2.2f, 0); Lado(g, new[] { "me_missil", "me_contentor", "me_contentor", "me_consola" }, -1, 35f, -26f, 48f, 1.25f, 2.2f, 1);
            Lado(g, new[] { "cd_predio_a", "cd_predio_b" }, 1, 52f, -34f, 52f, 1f, 4f, 0); Lado(g, new[] { "cd_predio_b", "cd_predio_a" }, -1, 52f, -34f, 52f, 1f, 4f, 0);
            Peca(g, "me_reator", -30f, 0f, 74f, 0f, 0.75f); Peca(g, "me_reator", 34f, 0f, 76f, 40f, 0.75f); Peca(g, "g_mecha", 8f, 0f, 63f, 180f, 0.8f); Peca(g, "g_robo", -58f, 0f, 60f, 160f, 0.55f);
            for (int i = 0; i < 11; i++) { float x = -60f + i * 12f; Peca(g, "jm_candeeiro", x, 0f, 57.2f, 0f); Cubo(g, new Vector3(x + 6f, 0.05f, 47.4f), new Vector3(7f, 0.06f, 0.16f), M("40e0ff", 2.2f)); Cubo(g, new Vector3(x + 6f, 0.05f, 56.4f), new Vector3(7f, 0.06f, 0.16f), M("ffb02a", 1.8f)); }
            for (int i = 0; i < 3; i++) { Peca(g, "me_contentor", 24.6f, 0f, 20f + i * 9f, i * 25f, 0.6f); Peca(g, "me_missil", -24.8f, 0f, 21f + i * 9f, 180f, 0.55f); }
            Luz(g, new Vector3(0, 7f, 40f), new Color(0.5f, 0.85f, 1f), 30f, 2.2f);
        }

        void RuaDestruida(Transform g)
        {
            Fila(g, new[] { "dm_ruina0", "dm_ruina3", "dm_ruina1", "dm_ruina2", "dm_ruina3" }, -90f, 90f, 60.5f, 0.95f, 1.5f, 0); Fila(g, new[] { "dm_ruina2", "dm_ruina1", "dm_ruina0" }, -100f, 100f, 90f, 1.35f, 5f, 1);
            Lado(g, new[] { "dm_ruina3", "dm_ruina1", "dm_ruina0" }, 1, 35f, -26f, 48f, 0.9f, 1.4f, 0); Lado(g, new[] { "dm_ruina1", "dm_ruina0", "dm_ruina3" }, -1, 35f, -26f, 48f, 0.9f, 1.4f, 0);
            string[] r = { "de_carro0", "de_entulho2", "de_carro2", "de_poste", "de_carro1", "de_laje", "de_carrinha", "de_semaforo", "de_bidao", "de_viga" };
            for (int i = 0; i < 16; i++) { float x = -70f + i * 9.4f; Peca(g, r[(i * 3) % r.Length], x, 0f, i % 3 == 0 ? 50.4f : i % 3 == 1 ? 54.2f : 57.8f, i * 71f); }
            for (int i = 0; i < 9; i++) Peca(g, i % 2 == 0 ? "de_tronco" : "de_entulho0", -60f + i * 15f, 0f, 58.6f, i * 90f, i % 2 == 0 ? 1.1f : 0.75f);
            for (int k = -1; k <= 1; k += 2) for (int i = 0; i < 3; i++) { Peca(g, i == 1 ? "de_casa" : i == 0 ? "de_muro0" : "de_entulho0", k * 30.5f, 0f, 18f + i * 10f, k * 70f + i * 40f, 0.9f); Peca(g, "de_tronco", k * 26f, 0f, 22f + i * 10f, i * 100f, 0.9f); }
            foreach (var q in new[] { new Vector3(-31f, 0.4f, 27f), new Vector3(14f, 0.5f, 56f), new Vector3(-40f, 0.4f, 52f), new Vector3(47f, 0.4f, 58f), new Vector3(32f, 0.4f, 36f) }) { Peca(g, "es_fogo", q.x, 0f, q.z, q.x * 9f, 0.7f); Luz(g, q + Vector3.up * 1.6f, new Color(1f, 0.55f, 0.2f), 13f, 3f).gameObject.AddComponent<ITMGalpaoPisca>(); }
            Peca(g, "de_autocarro", -8f, 0f, 53f, 62f);
        }

        void RuaEspectro(Transform g)
        {
            Fila(g, new[] { "er_torre2", "er_arvore", "er_torre1", "er_cristal", "er_arvore" }, -86f, 86f, 60f, 0.62f, 1.8f, 0); Peca(g, "er_castelo", 0f, 0f, 118f, 180f, 1.0f); Peca(g, "er_arco", 0f, 0f, 68f, 180f, 0.62f);
            Peca(g, "er_ilha", -62f, 26f, 112f, 20f, 0.9f); Peca(g, "er_ilha", 66f, 34f, 104f, 200f, 0.8f); Peca(g, "er_ilha", 92f, 20f, 60f, 90f, 0.6f);
            Lado(g, new[] { "er_torre2", "er_lapide", "er_arvore", "er_lapide", "er_torre1" }, 1, 36f, -26f, 50f, 0.7f, 1.8f, 0); Lado(g, new[] { "er_lapide", "er_torre1", "er_lapide", "er_arvore", "er_torre2" }, -1, 36f, -26f, 50f, 0.7f, 1.8f, 0);
            for (int i = 0; i < 9; i++) { Peca(g, i % 3 == 0 ? "er_cristal" : i % 3 == 1 ? "er_lapide" : "er_arvore", -56f + i * 14f, 0f, 58.4f, i * 60f, i % 3 == 0 ? 0.42f : 0.5f); if (i % 2 == 0) Luz(g, new Vector3(-56f + i * 14f, 2.6f, 57f), new Color(0.85f, 0.4f, 1f), 14f, 2.6f); }
            for (int k = -1; k <= 1; k += 2) for (int i = 0; i < 3; i++) { Peca(g, i == 1 ? "er_cristal" : "er_lapide", k * 25.6f, 0f, 20f + i * 10f, i * 50f, i == 1 ? 0.35f : 0.45f); }
            Peca(g, "er_estatua", -30f, 0f, 44f, 150f, 0.6f); Peca(g, "er_estatua", 30f, 0f, 44f, 210f, 0.6f);
        }
    }
}
