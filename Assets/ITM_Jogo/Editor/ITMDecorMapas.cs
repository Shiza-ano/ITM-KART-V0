using System.Collections.Generic;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

namespace ITMJogo.Editor
{
    // Despacho dos objetos de cada mapa + peças novas (mar, rampas) + luz/céu de cada tema.
    static partial class ITMDecor
    {
        public static void ConstruirMapa(ObjMapa[] objs, string tema, string nomeMapa, ExtraMapa ex)
        {
            var raiz = new GameObject("ITM_Cenario").transform;
            var itens = new GameObject("ITM_Itens").transform;
            ignorados = 0;
            pecasNeve.Clear();
            var casas = new Juntador();
            var estatico = new Juntador();
            for (int i = 0; i < objs.Length; i++)
            {
                if (i % 100 == 0) EditorUtility.DisplayProgressBar("ITM Kart: " + nomeMapa, "Cenário (" + i + "/" + objs.Length + ")", 0.45f + 0.5f * i / objs.Length);
                var o = new O(objs[i]);
                // 22/12: "gigante:<id>" = personagem do elenco com s.x metros de altura (ITMGigante monta-o em jogo e nas fotos)
                if (o.t.StartsWith("gigante:")) { var gg = Grupo(raiz, "Gigante", o.x, o.y, o.z, o.yaw).gameObject.AddComponent<ITMJogo.ITMGigante>(); gg.id = int.Parse(o.t.Substring(8)); gg.altura = o.sx; continue; }
                if (o.t.StartsWith("piso:") || o.t.StartsWith("forro:")) { PisoForro(estatico, o); continue; }
                switch (o.t)
                {
                    // ---- comuns
                    case "moeda": Moeda(itens, o); break;
                    case "caixa": Caixa(itens, o); break;
                    case "rampa": Rampa(raiz, o); break;
                    case "chevron": if (!PlacaCurva(raiz, estatico, o)) Chevron(raiz, o); break;
                    case "pneus": Pneus(raiz, o); break;
                    case "candeeiro": if (PecaKit(estatico, "cr_candeeiro", new Vector3(o.x, o.y, o.z), Yaw(o.yaw), Vector3.one)) Bloqueio(raiz, "Colisor_candeeiro", new Vector3(o.x, o.y + 3.3f, o.z), Quaternion.identity, new Vector3(0.4f, 6.6f, 0.4f)); else Candeeiro(raiz, o); break;
                    case "palmeira":
                        if (Planta(estatico, o, "pk_palma" + (1 + Sorte(o, 6)), 10.5f * o.sy)) Bloqueio(raiz, "Colisor_palmeira", new Vector3(o.x, o.y + 1.5f, o.z), Quaternion.identity, new Vector3(0.7f, 3f, 0.7f));
                        else Palmeira(raiz, o);
                        break;
                    case "arco": if (!Portico(raiz, estatico, o)) Arco(raiz, o); break;
                    case "passeio":   // p = (amostra inicial, amostra final, lado ±1), s = (distância à berma, largura, -)
                        estatico.Add(ITMConstrutorMapa.Passeio(Mathf.RoundToInt(o.x), Mathf.RoundToInt(o.y), o.z, o.sx, o.sy), Matrix4x4.identity, Mat("Calcadao", Color.white, "calcada_copacabana", 0.2f)); break;
                    case "mar": Mar(raiz, o); break;
                    case "mar_verde": Mar(raiz, o, true); break;   // v0.9o: a Lagoa Verde das Sete Cidades
                    case "dirigivel": Dirigivel(raiz, o); break;
                    // ---- favela
                    case "casa": Casa(casas, o); break;
                    case "cristo": Cristo(raiz, o); break;
                    case "rocha": Rocha(raiz, o); break;
                    case "cascata": Cascata(raiz, o); break;
                    case "grafite": Grafite(raiz, o); break;
                    case "espectro_gigante": EspectroGigante(raiz, o); break;   // 21/12: o Espectro gigante no céu, a olhar para o jogador
                    case "fio": Fio(casas, o); break;               // 21/12: fio elétrico a cair entre dois pontos (p -> s)
                    case "poste_gato": PosteGato(casas, o); break;  // 21/12: poste de betão com os "gatos" de luz
                    default: ObjetoTema(raiz, estatico, o, tema); break;
                }
            }
            var rc = new GameObject("Casas (juntas)").transform; rc.SetParent(raiz, false);
            casas.Criar(rc, nomeMapa + "_Casas");
            var re = new GameObject("Cenario (junto)").transform; re.SetParent(raiz, false);
            estatico.Criar(re, nomeMapa + "_Cenario");
            CamadaNeve(raiz, nomeMapa, tema);   // REMAKE: versão com neve (desligada até se escolher NEVE)
            if (ignorados > 0) Debug.Log("ITM: " + nomeMapa + " - " + ignorados + " peças de cenário tiradas por estarem no meio da pista");
            // o dirigível dá a volta ao mapa todo
            foreach (var d in raiz.GetComponentsInChildren<ITMDirigivel>()) d.raio = 150f;
        }

        // 21/12: ESPECTRO GIGANTE — silhueta encapuzada de s.y metros, no céu, com os olhos magenta que seguem a câmara
        // (ITMEspectroOlha). Não é juntado: é um objeto à parte para a cabeça poder rodar.
        static void EspectroGigante(Transform raiz, O o)
        {
            float h = Mathf.Max(20f, o.sy);
            var g = Grupo(raiz, "EspectroGigante", o.x, o.y, o.z, o.yaw);
            var manto = Mat("EspectroManto", new Color(0.09f, 0.03f, 0.16f), null, 0.1f, new Color(0.12f, 0.03f, 0.22f));
            var negro = Mat("EspectroNegro", new Color(0.02f, 0.01f, 0.04f), null, 0.05f);
            var olho = Mat("EspectroOlho", new Color(1f, 0.2f, 1f), null, 0.5f, new Color(4f, 0.6f, 4f));
            System.Func<Transform, PrimitiveType, Vector3, Vector3, Material, Transform> P = (pai, t, pos, esc, m) =>
            {
                var go = GameObject.CreatePrimitive(t); Object.DestroyImmediate(go.GetComponent<Collider>());
                go.transform.SetParent(pai, false); go.transform.localPosition = pos; go.transform.localScale = esc;
                go.GetComponent<Renderer>().sharedMaterial = m; go.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                return go.transform;
            };
            P(g, PrimitiveType.Capsule, new Vector3(0, h * 0.35f, 0), new Vector3(h * 0.38f, h * 0.36f, h * 0.22f), manto);
            P(g, PrimitiveType.Sphere, new Vector3(-h * 0.24f, h * 0.55f, 0), new Vector3(h * 0.2f, h * 0.14f, h * 0.18f), manto);
            P(g, PrimitiveType.Sphere, new Vector3(h * 0.24f, h * 0.55f, 0), new Vector3(h * 0.2f, h * 0.14f, h * 0.18f), manto);
            var cab = new GameObject("Cabeca").transform; cab.SetParent(g, false); cab.localPosition = new Vector3(0, h * 0.8f, 0);
            P(cab, PrimitiveType.Sphere, Vector3.zero, new Vector3(h * 0.24f, h * 0.27f, h * 0.24f), manto);
            P(cab, PrimitiveType.Sphere, new Vector3(0, -h * 0.01f, h * 0.05f), new Vector3(h * 0.17f, h * 0.2f, h * 0.15f), negro);
            P(cab, PrimitiveType.Sphere, new Vector3(h * 0.045f, h * 0.01f, h * 0.115f), new Vector3(h * 0.05f, h * 0.022f, h * 0.02f), olho);
            P(cab, PrimitiveType.Sphere, new Vector3(-h * 0.045f, h * 0.01f, h * 0.115f), new Vector3(h * 0.05f, h * 0.022f, h * 0.02f), olho);
            var bico = P(cab, PrimitiveType.Capsule, new Vector3(0, h * 0.13f, -h * 0.06f), new Vector3(h * 0.08f, h * 0.1f, h * 0.08f), manto);
            bico.localRotation = Quaternion.Euler(-35f, 0, 0);
            var luz = new GameObject("LuzOlhos").AddComponent<Light>(); luz.transform.SetParent(cab, false); luz.transform.localPosition = new Vector3(0, 0, h * 0.2f);
            luz.type = LightType.Point; luz.color = new Color(1f, 0.3f, 1f); luz.range = h * 0.8f; luz.intensity = 3f; luz.shadows = LightShadows.None;
            cab.gameObject.AddComponent<ITMEspectroOlha>();
            // 21/12 (noite): em jogo troca esta silhueta pelo MODELO VERDADEIRO do Espectro, a andar e a olhar para o jogador
            var eg = g.gameObject.AddComponent<ITMJogo.ITMEspectroGigante>(); eg.altura = h; eg.raio = Mathf.Clamp(h * 0.08f, 15f, 25f);
        }

        // 21/12: fio elétrico com barriga (catenária aproximada por 8 segmentos), de (x,y,z) até (sx,sy,sz)
        static void Fio(Juntador j, O o)
        {
            var a = new Vector3(o.x, o.y, o.z); var b = new Vector3(o.sx, o.sy, o.sz);
            float d = Vector3.Distance(a, b), barriga = Mathf.Clamp(d * 0.08f, 0.2f, 1.6f);
            var m = Mat("FioEletrico", new Color(0.06f, 0.06f, 0.07f), null, 0.2f);
            Vector3 ant = a;
            for (int k = 1; k <= 8; k++)
            {
                float t = k / 8f;
                var q = Vector3.Lerp(a, b, t) + Vector3.down * barriga * 4f * t * (1f - t);
                var dir = q - ant; float l = dir.magnitude;
                if (l > 0.01f) j.Add(malhaCubo, Matrix4x4.TRS((ant + q) * 0.5f, Quaternion.LookRotation(dir), new Vector3(0.045f, 0.045f, l + 0.02f)), m);
                ant = q;
            }
        }

        static void PosteGato(Juntador j, O o)
        {
            var rot = Yaw(o.yaw); var p0 = new Vector3(o.x, o.y, o.z);
            var bet = Mat("PosteBetao", new Color(0.6f, 0.6f, 0.58f), "betao", 0.05f);
            var preto = Mat("FioEletrico", new Color(0.06f, 0.06f, 0.07f), null, 0.2f);
            j.Add(malhaCilindro, Matrix4x4.TRS(p0 + Vector3.up * 4.5f, Quaternion.identity, new Vector3(0.32f, 4.5f, 0.32f)), bet);
            j.Add(malhaCubo, Matrix4x4.TRS(p0 + Vector3.up * 8.3f, rot, new Vector3(2.4f, 0.16f, 0.16f)), bet);
            j.Add(malhaCilindro, Matrix4x4.TRS(p0 + rot * new Vector3(0.45f, 7.2f, 0.3f), Quaternion.identity, new Vector3(0.6f, 0.5f, 0.6f)), Mat("Transformador", new Color(0.42f, 0.45f, 0.43f), null, 0.3f, null, null, false, 0.5f));
            // novelo de "gatos": rolos de fio pendurados à volta do poste
            for (int k = 0; k < 7; k++)
            {
                float a = k * 0.9f, y = 6.0f + (k % 3) * 0.35f;
                j.Add(malhaEsfera, Matrix4x4.TRS(p0 + new Vector3(Mathf.Cos(a) * 0.32f, y, Mathf.Sin(a) * 0.32f), Quaternion.Euler(0, k * 40, 0), new Vector3(0.5f, 0.28f, 0.42f)), preto);
            }
            for (int k = 0; k < 3; k++)
                j.Add(malhaCubo, Matrix4x4.TRS(p0 + rot * new Vector3(-0.9f + k * 0.9f, 8.42f, 0), Quaternion.identity, new Vector3(0.1f, 0.12f, 0.1f)), Mat("Isolador", new Color(0.85f, 0.85f, 0.8f), null, 0.5f));
        }

        // objetos próprios de cada tema (Colgaia, Porto, Pizzaria) — ver ITMDecorTemas.cs
        static partial void ObjetoTemaParcial(Transform raiz, Juntador j, O o, string tema, ref bool feito);

        static void ObjetoTema(Transform raiz, Juntador j, O o, string tema)
        {
            bool feito = false;
            ObjetoTemaParcial(raiz, j, o, tema, ref feito);
            if (!feito) Debug.LogWarning("ITM: objeto desconhecido '" + o.t + "' no tema " + tema);
        }

        // Rampa de salto (cunha) em cima da pista.
        // As "rampas" agora são PLACAS DE TURBO no chão (os testes mostraram que as rampas só davam bugs).
        static void Rampa(Transform pai, O o)
        {
            // segue a inclinação da estrada (na subida a placa plana ficava metida dentro do asfalto)
            Vector3 pp, fr;
            float y = o.y, inclin = 0f;
            if (ITMConstrutorMapa.PistaPerto(new Vector3(o.x, o.y, o.z), out pp, out fr))
            {
                y = Mathf.Max(o.y, pp.y);
                var dirPlaca = Yaw(o.yaw) * Vector3.forward;
                float h = new Vector2(fr.x, fr.z).magnitude;
                inclin = -Mathf.Atan2(fr.y, Mathf.Max(h, 0.01f)) * Mathf.Rad2Deg;
                if (Vector3.Dot(dirPlaca, new Vector3(fr.x, 0f, fr.z)) < 0f) inclin = -inclin;
            }
            var g = Grupo(pai, "PlacaTurbo", o.x, y + 0.07f, o.z, o.yaw);
            g.localRotation = Quaternion.Euler(inclin, o.yaw, 0f);
            float larg = Mathf.Min(o.sx, 5f), comp = 6f;
            var fundo = Mat("PlacaTurboFundo", new Color(0.12f, 0.12f, 0.16f), null, 0.6f, null, null, false, 0.4f);
            var seta = Mat("PlacaTurboSeta", new Color(1f, 0.62f, 0.1f), null, 0.5f, new Color(1.6f, 0.9f, 0.15f));
            var borda = Mat("PlacaTurboBorda", new Color(1f, 0.82f, 0.25f), null, 0.5f, new Color(0.8f, 0.6f, 0.1f));
            Prim(PrimitiveType.Cube, g, "Placa", new Vector3(0, 0.02f, 0), Vector3.zero, new Vector3(larg, 0.04f, comp), fundo);
            foreach (float lado in new[] { -1f, 1f })
                Prim(PrimitiveType.Cube, g, "Borda", new Vector3(lado * larg * 0.5f, 0.03f, 0), Vector3.zero, new Vector3(0.18f, 0.06f, comp), borda);
            var setas = new List<Renderer>();
            for (int k = 0; k < 3; k++)
            {
                float z = -1.8f + k * 1.8f;
                var s = new GameObject("Seta" + k).transform;
                s.SetParent(g, false);
                s.localPosition = new Vector3(0, 0.05f, z);
                foreach (float lado in new[] { -1f, 1f })
                {
                    float braco = larg * 0.42f;
                    // chevron "^" a apontar para a frente (o sentido da corrida); antes estava ao contrário
                    var b = Prim(PrimitiveType.Cube, s, "Braco", new Vector3(lado * braco * 0.42f, 0, braco * 0.28f), new Vector3(0, lado * 35f, 0), new Vector3(braco, 0.04f, 0.45f), seta);
                    setas.Add(b.GetComponent<Renderer>());
                }
            }
            var trig = g.gameObject.AddComponent<BoxCollider>();
            trig.isTrigger = true;
            trig.center = new Vector3(0, 1f, 0);
            trig.size = new Vector3(larg + 0.6f, 2f, comp);
            g.gameObject.layer = LayerIgnorar;
            var pt = g.gameObject.AddComponent<ITMPlacaTurbo>();
            pt.setas = setas.ToArray();
        }

        static void Mar(Transform pai, O o, bool verde = false)
        {
            var agua = verde ? Mat("LagoaVerde", new Color(0.32f, 0.7f, 0.45f), "agua", 0.95f, new Color(0.03f, 0.14f, 0.08f), new Vector2(o.sx / 20f, o.sz / 20f))
                             : Mat("Mar", new Color(0.3f, 0.62f, 0.9f), "agua", 0.95f, new Color(0.03f, 0.1f, 0.18f), new Vector2(o.sx / 20f, o.sz / 20f));
            // 21/12 (noite): água a sério — shader "Simple stylized water" (URP) do pacote do Augusto: transparente, mais clara
            // na margem e escura no fundo, ondinhas e espuma na costa. Se o shader faltar, fica a água antiga.
            var sw = Shader.Find("Custom/SimpleWaterURP");
            if (sw != null)
            {
                string nm = verde ? "LagoaEstilizada" : "MarEstilizado";
                var caminho = "Assets/ITM_Jogo/Mapas/Gerado/Materiais/" + nm + ".mat";
                var ma = AssetDatabase.LoadAssetAtPath<Material>(caminho);
                if (ma == null) { ma = new Material(sw); AssetDatabase.CreateAsset(ma, caminho); } else ma.shader = sw;
                ma.SetFloat("_WaveStrength", 0f);
                ma.SetColor("_ShallowColor", verde ? new Color(0.45f, 0.85f, 0.6f, 0.45f) : new Color(0.35f, 0.85f, 0.85f, 0.45f));
                ma.SetColor("_DeepColor", verde ? new Color(0.05f, 0.3f, 0.15f, 0.95f) : new Color(0.02f, 0.2f, 0.4f, 0.95f));
                ma.SetFloat("_WaterDepth", 4f);
                var nmTex = AssetDatabase.LoadAssetAtPath<Texture2D>(PastaTex + "agua_ondas.png");
                if (nmTex != null) ma.SetTexture("_NormalMap", nmTex);
                ma.SetFloat("_NormalTiling", 0.08f); ma.SetFloat("_NormalStrength", 0.6f); ma.SetFloat("_NormalSpeed", 0.15f);
                var esp = AssetDatabase.LoadAssetAtPath<Texture2D>(PastaTex + "agua.png");
                if (esp != null) ma.SetTexture("_FoamNoiseTex", esp);
                ma.SetFloat("_FoamTiling", 0.2f); ma.SetFloat("_FoamDistance", 0.6f);
                EditorUtility.SetDirty(ma);
                agua = ma;
            }
            var g = Prim(PrimitiveType.Cube, pai, "Mar", new Vector3(o.x, o.y, o.z), new Vector3(0, o.yaw, 0), new Vector3(o.sx, 0.2f, o.sz), agua);
            g.AddComponent<ITMCascata>().velocidade = new Vector2(0.01f, 0.03f);
        }

        // ------------------------------------------------------------ luz e céu
        public static void Ambiente(string tema, ExtraMapa ex)
        {
            Light sol = null;
            foreach (var l in Object.FindObjectsByType<Light>(FindObjectsSortMode.InstanceID)) if (l.type == LightType.Directional) { sol = l; break; }
            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.Linear;
            switch (tema)
            {
                case "porto":
                    if (sol) { sol.transform.rotation = Quaternion.Euler(22, 70, 0); sol.color = new Color(1f, 0.82f, 0.62f); sol.intensity = 2.4f; }
                    RenderSettings.fogColor = new Color(0.95f, 0.78f, 0.62f);
                    RenderSettings.fogStartDistance = 200; RenderSettings.fogEndDistance = 900;
                    break;
                case "pizzaria":
                    if (sol) { sol.intensity = 0.45f; sol.color = new Color(1f, 0.78f, 0.6f); }
                    RenderSettings.ambientMode = AmbientMode.Flat;
                    RenderSettings.ambientLight = new Color(0.50f, 0.40f, 0.42f);
                    RenderSettings.fogColor = new Color(0.12f, 0.07f, 0.09f);
                    RenderSettings.fogStartDistance = 60; RenderSettings.fogEndDistance = 340;
                    break;
                default:
                    if (sol) { sol.transform.rotation = Quaternion.Euler(50, -30, 0); sol.intensity = 2.6f; }
                    RenderSettings.fogColor = new Color(0.72f, 0.84f, 0.95f);
                    RenderSettings.fogStartDistance = 260; RenderSettings.fogEndDistance = 950;
                    break;
            }
            // mapas novos: valores do ficheiro do mapa
            if (ex == null) return;
            if (sol && !string.IsNullOrEmpty(ex.sol))
            {
                sol.color = ITMUI.Hex(ex.sol);
                sol.transform.rotation = Quaternion.Euler(ex.solAlt, ex.solRumo, 0);
            }
            if (sol && ex.solInt >= 0f) sol.intensity = ex.solInt;
            if (!string.IsNullOrEmpty(ex.ambiente))
            {
                RenderSettings.ambientMode = AmbientMode.Flat;
                RenderSettings.ambientLight = ITMUI.Hex(ex.ambiente);
            }
            if (!string.IsNullOrEmpty(ex.nevoeiroCor)) RenderSettings.fogColor = ITMUI.Hex(ex.nevoeiroCor);
            if (ex.nevIni >= 0f) RenderSettings.fogStartDistance = ex.nevIni;
            if (ex.nevFim >= 0f) RenderSettings.fogEndDistance = ex.nevFim;
            if (!string.IsNullOrEmpty(ex.ceuTopo))
            {
                var sh = Shader.Find("Skybox/Procedural");
                if (sh != null)
                {
                    string caminho = "Assets/ITM_Jogo/Mapas/Gerado/Materiais/Ceu_" + ex.ceuTopo + "_" + ex.ceuChao + ".mat";
                    var m = AssetDatabase.LoadAssetAtPath<Material>(caminho);
                    if (m == null) { m = new Material(sh); AssetDatabase.CreateAsset(m, caminho); }
                    m.SetColor("_SkyTint", ITMUI.Hex(ex.ceuTopo));
                    m.SetColor("_GroundColor", ITMUI.Hex(string.IsNullOrEmpty(ex.ceuChao) ? ex.ceuTopo : ex.ceuChao));
                    m.SetFloat("_Exposure", ex.ceuExposicao);
                    m.SetFloat("_AtmosphereThickness", 1.0f);
                    m.SetFloat("_SunSize", 0.04f);
                    EditorUtility.SetDirty(m);
                    RenderSettings.skybox = m;
                    DynamicGI.UpdateEnvironment();
                }
            }
            // 21/12 (noite): céu PINTADO do mapa (Ferramentas/remake/ceus.py) ou fotografia; o sol e as nuvens do Karting saem
            var pintado = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Textures/Ceus/ceu_" + ITMConstrutorMapa.NomeMapa.Replace("ITM_", "") + ".png");
            if (pintado != null)
            {
                string cm = "Assets/ITM_Jogo/Mapas/Gerado/Materiais/CeuPintado_" + ITMConstrutorMapa.NomeMapa + ".mat";
                var mc = AssetDatabase.LoadAssetAtPath<Material>(cm); var shp = Shader.Find("Skybox/Panoramic");
                if (mc == null) { mc = new Material(shp); AssetDatabase.CreateAsset(mc, cm); }
                mc.shader = shp; mc.SetTexture("_MainTex", pintado); mc.SetFloat("_Mapping", 1f); mc.SetFloat("_ImageType", 0f); mc.SetFloat("_Exposure", 1f); mc.SetFloat("_Rotation", 0f);
                EditorUtility.SetDirty(mc); RenderSettings.skybox = mc;
                RenderSettings.defaultReflectionMode = DefaultReflectionMode.Skybox; DynamicGI.UpdateEnvironment();
                SemSolNemNuvens(sol); return;
            }
            // REMAKE: céu HDRI do Poly Haven (também dá a luz ambiente e os reflexos, se o mapa não tiver ambiente próprio)
            if (!string.IsNullOrEmpty(ex.ceuHdri))
            {
                var ceu = ITMRemake.ITMRemakeRecursos.Ceu(ex.ceuHdri);
                if (ceu == null) { ITMRemake.ITMRemakeRecursos.Preparar(false); ceu = ITMRemake.ITMRemakeRecursos.Ceu(ex.ceuHdri); }
                if (ceu != null)
                {
                    RenderSettings.skybox = ceu;
                    // luz ambiente por 3 cores: a do céu ("Skybox") só existe depois de cozida e as sombras ficavam PRETAS
                    if (string.IsNullOrEmpty(ex.ambiente)) { RenderSettings.ambientMode = AmbientMode.Trilight; RenderSettings.ambientSkyColor = new Color(0.62f, 0.72f, 0.88f); RenderSettings.ambientEquatorColor = new Color(0.56f, 0.56f, 0.56f); RenderSettings.ambientGroundColor = new Color(0.36f, 0.32f, 0.28f); RenderSettings.ambientIntensity = 1f; }
                    if (sol != null && string.IsNullOrEmpty(ex.sol)) sol.color = new Color(1f, 0.95f, 0.86f);   // a luz do Karting é cor de laranja
                    RenderSettings.defaultReflectionMode = DefaultReflectionMode.Skybox;
                    DynamicGI.UpdateEnvironment();
                    SemSolNemNuvens(sol);
                }
            }
        }

        // o "sol" do Karting é uma bola lisa enorme presa à luz, e as nuvens são blocos: destoam de um céu a sério
        static void SemSolNemNuvens(Light sol)
        {
            if (sol != null) foreach (var r in sol.GetComponentsInChildren<Renderer>(true)) r.enabled = false;
            foreach (var t in Object.FindObjectsByType<Transform>(FindObjectsSortMode.None)) if (t != null && t.name == "Clouds") Object.DestroyImmediate(t.gameObject);   // desligadas voltavam a aparecer (o MeshCombiner junta-as no arranque)
            foreach (var mc in Object.FindObjectsByType<MeshCombiner>(FindObjectsSortMode.None)) { mc.combineParents.RemoveAll(g => g == null); EditorUtility.SetDirty(mc); }
        }
    }
}
