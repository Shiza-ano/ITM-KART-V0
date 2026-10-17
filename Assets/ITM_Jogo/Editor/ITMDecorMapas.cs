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
            var casas = new Juntador();
            var estatico = new Juntador();
            for (int i = 0; i < objs.Length; i++)
            {
                if (i % 100 == 0) EditorUtility.DisplayProgressBar("ITM Kart: " + nomeMapa, "Cenário (" + i + "/" + objs.Length + ")", 0.45f + 0.5f * i / objs.Length);
                var o = new O(objs[i]);
                switch (o.t)
                {
                    // ---- comuns
                    case "moeda": Moeda(itens, o); break;
                    case "caixa": Caixa(itens, o); break;
                    case "rampa": Rampa(raiz, o); break;
                    case "chevron": Chevron(raiz, o); break;
                    case "pneus": Pneus(raiz, o); break;
                    case "candeeiro": Candeeiro(raiz, o); break;
                    case "palmeira": Palmeira(raiz, o); break;
                    case "arco": Arco(raiz, o); break;
                    case "mar": Mar(raiz, o); break;
                    case "dirigivel": Dirigivel(raiz, o); break;
                    // ---- favela
                    case "casa": Casa(casas, o); break;
                    case "cristo": Cristo(raiz, o); break;
                    case "rocha": Rocha(raiz, o); break;
                    case "cascata": Cascata(raiz, o); break;
                    case "grafite": Grafite(raiz, o); break;
                    default: ObjetoTema(raiz, estatico, o, tema); break;
                }
            }
            var rc = new GameObject("Casas (juntas)").transform; rc.SetParent(raiz, false);
            casas.Criar(rc, nomeMapa + "_Casas");
            var re = new GameObject("Cenario (junto)").transform; re.SetParent(raiz, false);
            estatico.Criar(re, nomeMapa + "_Cenario");
            // o dirigível dá a volta ao mapa todo
            foreach (var d in raiz.GetComponentsInChildren<ITMDirigivel>()) d.raio = 150f;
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
        static void Rampa(Transform pai, O o)
        {
            var g = Grupo(pai, "Rampa", o.x, o.y, o.z, o.yaw);
            float w = o.sx * 0.5f, h = o.sy, l = o.sz * 0.5f;
            var v = new[]
            {
                new Vector3(-w, 0, -l), new Vector3(w, 0, -l), new Vector3(-w, h, l), new Vector3(w, h, l), // rampa
                new Vector3(-w, 0, l), new Vector3(w, 0, l),                                                   // base de trás
            };
            var m = new Mesh { name = "Rampa" };
            m.vertices = new[]
            {
                v[0], v[2], v[1], v[3],          // 0-3 topo inclinado
                v[2], v[4], v[3], v[5],          // 4-7 traseira
                v[0], v[4], v[2],                // 8-10 lado esquerdo
                v[1], v[3], v[5],                // 11-13 lado direito
            };
            m.uv = new[]
            {
                new Vector2(0, 0), new Vector2(0, 1), new Vector2(1, 0), new Vector2(1, 1),
                new Vector2(0, 1), new Vector2(0, 0), new Vector2(1, 1), new Vector2(1, 0),
                new Vector2(0, 0), new Vector2(1, 0), new Vector2(1, 1),
                new Vector2(0, 0), new Vector2(1, 1), new Vector2(1, 0),
            };
            m.triangles = new[] { 0, 1, 2, 2, 1, 3, 4, 5, 6, 6, 5, 7, 8, 9, 10, 11, 12, 13 };
            m.RecalculateNormals(); m.RecalculateBounds();
            string caminho = PastaGerado + "/Malhas/Rampa_" + Mathf.Abs(o.GetHashCode()) + "_" + rnd.Next(100000) + ".asset";
            AssetDatabase.CreateAsset(m, caminho);
            var go = new GameObject("Cunha");
            go.transform.SetParent(g, false);
            go.layer = LayerPista;
            go.AddComponent<MeshFilter>().sharedMesh = m;
            go.AddComponent<MeshRenderer>().sharedMaterial = Mat("Chevron", Color.white, "chevron", 0.3f, new Color(0.15f, 0.12f, 0f));
            var mc = go.AddComponent<MeshCollider>(); mc.sharedMesh = m; mc.convex = true;
        }

        static void Mar(Transform pai, O o)
        {
            var agua = Mat("Mar", new Color(0.3f, 0.62f, 0.9f), "agua", 0.95f, new Color(0.03f, 0.1f, 0.18f), new Vector2(o.sx / 20f, o.sz / 20f));
            var g = Prim(PrimitiveType.Cube, pai, "Mar", new Vector3(o.x, o.y, o.z), new Vector3(0, o.yaw, 0), new Vector3(o.sx, 0.2f, o.sz), agua);
            g.AddComponent<ITMCascata>().velocidade = new Vector2(0.01f, 0.03f);
        }

        // ------------------------------------------------------------ luz e céu
        public static void Ambiente(string tema, ExtraMapa ex)
        {
            Light sol = null;
            foreach (var l in Object.FindObjectsOfType<Light>()) if (l.type == LightType.Directional) { sol = l; break; }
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
                    if (sol) { sol.intensity = 0.15f; sol.color = new Color(0.5f, 0.55f, 0.9f); }
                    RenderSettings.ambientMode = AmbientMode.Flat;
                    RenderSettings.ambientLight = new Color(0.16f, 0.15f, 0.22f);
                    RenderSettings.fogColor = new Color(0.04f, 0.03f, 0.06f);
                    RenderSettings.fogStartDistance = 25; RenderSettings.fogEndDistance = 140;
                    break;
                default:
                    if (sol) { sol.transform.rotation = Quaternion.Euler(50, -30, 0); sol.intensity = 2.6f; }
                    RenderSettings.fogColor = new Color(0.72f, 0.84f, 0.95f);
                    RenderSettings.fogStartDistance = 260; RenderSettings.fogEndDistance = 950;
                    break;
            }
        }
    }
}
