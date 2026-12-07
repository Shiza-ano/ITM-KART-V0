using System.Collections.Generic;
using System.Reflection;
using KartGame.KartSystems;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace ITMJogo
{
    // Quando uma corrida abre, troca o kart do jogador pelo que foi escolhido no menu
    // e pinta os karts dos bots com cores ITM ao calhas.
    public static class ITMKartsNaCorrida
    {
        public static void AoCarregar(Scene cena)
        {
            ITMConducao.PerfilJogador = "";
            // V2.1r (bug do .exe numa conta NOVA): sem kart guardado saía logo daqui -> ficava o kart do Karting e os bots
            // não eram tratados (na corrida do rival apareciam 4 rivais). Agora usa o kart grátis.
            if (!PlayerPrefs.HasKey(ITMKarts.Chave)) { PlayerPrefs.SetString(ITMKarts.Chave, ITMLoja.KartGratis); PlayerPrefs.Save(); }
            var opcoes = ITMKarts.Opcoes;
            if (opcoes.Count == 0) return;

            ArcadeKart jogador = null;
            var bots = new List<ArcadeKart>();
            foreach (var raiz in cena.GetRootGameObjects())
                foreach (var k in raiz.GetComponentsInChildren<ArcadeKart>(true))
                {
                    if (!k.gameObject.activeInHierarchy) continue;
                    if (TemComponente(k.gameObject, "KartAgent")) bots.Add(k);
                    else if (jogador == null) jogador = k;
                }
            if (jogador == null) return;

            // V2.2 ONLINE: os amigos ficam nos lugares dos bots (sem bots) e cada um leva o kart e o piloto que escolheu na sala
            if (ITMOnline.EmCorrida) { PrepararOnline(cena, jogador, bots, opcoes); return; }

            // contra-relógio: sozinho na pista (os bots saem antes de começarem)
            if (ITMModo.Sozinho)
            {
                foreach (var b in bots) { b.gameObject.SetActive(false); Object.Destroy(b.gameObject); }
                bots.Clear();
            }
            // v0.9n TAÇAS: no evento do BOSS fica só um bot (o boss)
            if (ITMTacasAB.EmBoss && bots.Count > 1 && !ITMHistoria.BossComEscolta)   // V2.1: na 3.ª ronda do boss da história os outros protegem-no
            {
                for (int i = bots.Count - 1; i >= 1; i--) { bots[i].gameObject.SetActive(false); Object.Destroy(bots[i].gameObject); bots.RemoveAt(i); }
            }

            // bots: cores ITM diferentes da do jogador
            var op = opcoes[ITMKarts.IndiceEscolhido()];
            if (ITMGaragemTeste.AtivoNaCorrida)   // v0.9o: chassis do Kart ITM para todos (o kart da garagem vai por cima)
                foreach (var o in opcoes) if (o.chave == ITMLoja.KartGratis) { op = o; break; }
            if (!ITMLoja.KartDesbloqueado(op.chave))
                foreach (var o in opcoes) if (o.chave == ITMLoja.KartGratis) { op = o; break; }
            var livres = new List<int>();
            int skinJ = ITMKarts.SkinDe(op, 1);
            for (int i = 0; i < ITMKarts.Skins.Length; i++) if (i != skinJ) livres.Add(i);
            foreach (var b in bots)
            {
                if (livres.Count == 0) break;
                int j = Random.Range(0, livres.Count);
                ITMKarts.AplicarSkin(b.gameObject, livres[j]);
                livres.RemoveAt(j);
            }

            // jogador
            if (op.prefab == null) return;
            ITMConducao.PerfilJogador = op.chave + "|" + op.prefab.name;
            GameObject kart = jogador.gameObject;
            bool mesmoModelo = jogador.name.Replace("(Clone)", "").Trim() == op.prefab.name;
            if (!mesmoModelo) kart = Trocar(cena, jogador.gameObject, op.prefab);
            if (skinJ >= 0) ITMKarts.AplicarSkin(kart, skinJ);
            ITMVariantes.AplicarKart(kart, ITMVariantes.VarianteKart(1));
            {
                ITMGaragemTeste.NaCorrida(kart);   // v0.9g: o kart da garagem
                var gs = new List<GameObject>(); foreach (var b in bots) if (b != null) gs.Add(b.gameObject);
                ITMGaragemTeste.NosBots(gs);       // v0.9l: e os bots com os outros karts novos
            }

            // multijogador local: o jogador 2 fica no lugar de um bot, com o kart que escolheu
            ITMConducao.PerfilJogador2 = "";
            if (ITMMultijogador.Ativo && bots.Count > 0)
            {
                var op2 = op;   // v0.9o: o jogador 2 também no chassis ITM, com um kart da garagem por cima
                var botTroca = bots[0];
                var tb = botTroca.transform;
                Vector3 pos = tb.position; Quaternion rot = tb.rotation; Transform pai = tb.parent;
                botTroca.gameObject.SetActive(false);
                Object.Destroy(botTroca.gameObject);
                var k2 = Object.Instantiate(op2.prefab, pos, rot, pai);
                k2.name = "Kart Jogador 2";
                if (k2.scene != cena && k2.transform.parent == null) SceneManager.MoveGameObjectToScene(k2, cena);
                k2.AddComponent<ITMJogador2>();
                int skin2 = ITMKarts.SkinDe(op2, 2);
                if (skin2 >= 0) ITMKarts.AplicarSkin(k2, skin2);
                ITMVariantes.AplicarKart(k2, ITMVariantes.VarianteKart(2));
                ITMConducao.PerfilJogador2 = op2.chave + "|" + op2.prefab.name;
                ITMGaragemTeste.NoJogador2(k2);
                foreach (var ki in kart.GetComponentsInChildren<KeyboardInput>(true)) ki.Jogador = 1;
                foreach (var ki in k2.GetComponentsInChildren<KeyboardInput>(true)) ki.Jogador = 2;
            }
        }

        // V2.2 ONLINE: grelha igual em todos os PCs (os 5 lugares da cena pela ordem da pista e a ordem que o anfitrião
        // mandou); o meu kart vai para o meu lugar e os dos amigos aparecem nos outros, como ITMRemoto (seguem a rede)
        static void PrepararOnline(Scene cena, ArcadeKart jogador, List<ArcadeKart> bots, IList<ITMKarts.Opcao> opcoes)
        {
            ITMKarts.Opcao op = opcoes[0];
            foreach (var o in opcoes) if (o.chave == ITMLoja.KartGratis) { op = o; break; }
            var lugares = new List<Pose> { new Pose(jogador.transform.position, jogador.transform.rotation) };
            foreach (var b in bots) lugares.Add(new Pose(b.transform.position, b.transform.rotation));
            var pista = Object.FindFirstObjectByType<ITMPista>();
            var ord = ITMGrelhaOnline.Ordenar(lugares, pista != null ? pista.pontos : null);
            var grelha = ITMOnline.Grelha;
            Transform pai = bots.Count > 0 ? bots[0].transform.parent : jogador.transform.parent;
            var usados = new List<int>();
            System.Func<int, int> lugarNaGrelha = l =>
            {
                int gi = System.Array.IndexOf(grelha, l);
                if (gi < 0 || gi >= ord.Count || usados.Contains(gi)) { gi = 0; while (gi < ord.Count - 1 && usados.Contains(gi)) gi++; }
                usados.Add(gi);
                return gi;
            };

            // o meu kart
            GameObject kart = jogador.gameObject;
            if (op.prefab != null)
            {
                ITMConducao.PerfilJogador = op.chave + "|" + op.prefab.name;
                bool mesmoModelo = jogador.name.Replace("(Clone)", "").Trim() == op.prefab.name;
                if (!mesmoModelo) kart = Trocar(cena, jogador.gameObject, op.prefab);
            }
            // V2.2b: a carenagem ITM (ITM_Carenagem) tem de existir antes do kart da garagem ir por cima — sem ela o
            // NaCorrida desistia e ficava o kart original do Karting (era o que se via online)
            int skinOn = ITMKarts.SkinDe(op, 1);
            if (skinOn < 0) skinOn = 0;
            ITMKarts.AplicarSkin(kart, skinOn);
            var eu = ITMOnline.Eu;
            if (eu != null) ITMGaragemTeste.NoOnline(kart, eu.kart, eu.nivel, eu.ouro);
            var pe = ord[lugarNaGrelha(ITMOnline.MeuLugar)];
            Colocar(kart, pe);

            // os karts dos amigos
            foreach (var j in ITMOnline.Jogadores)
            {
                if (j.lugar == ITMOnline.MeuLugar || op.prefab == null) continue;
                var pose = ord[lugarNaGrelha(j.lugar)];
                var k = Object.Instantiate(op.prefab, pose.position, pose.rotation, pai);
                k.name = "Kart Online: " + j.nome;
                if (k.scene != cena && k.transform.parent == null) SceneManager.MoveGameObjectToScene(k, cena);
                var rem = k.AddComponent<ITMRemoto>();
                rem.lugar = j.lugar; rem.nome = j.nome; rem.piloto = j.piloto; rem.variante = j.variante;
                ITMKarts.AplicarSkin(k, skinOn);                       // V2.2b: carenagem primeiro (ver acima)
                ITMGaragemTeste.NoOnline(k, j.kart, j.nivel, j.ouro);
                rem.Preparar();
            }

            // sem bots
            foreach (var b in bots) { if (b == null) continue; b.gameObject.SetActive(false); Object.Destroy(b.gameObject); }
            bots.Clear();
        }

        static void Colocar(GameObject kart, Pose p)
        {
            kart.transform.SetPositionAndRotation(p.position, p.rotation);
            var rb = kart.GetComponent<Rigidbody>();
            if (rb != null) { rb.position = p.position; rb.rotation = p.rotation; rb.linearVelocity = Vector3.zero; rb.angularVelocity = Vector3.zero; }
        }

        static bool TemComponente(GameObject g, string tipo)
        {
            foreach (var c in g.GetComponents<MonoBehaviour>()) if (c != null && c.GetType().Name == tipo) return true;
            return false;
        }

        // Cria o kart novo no lugar do antigo e passa-lhe todas as referências (câmara, gestor do jogo...).
        static GameObject Trocar(Scene cena, GameObject velho, GameObject prefab)
        {
            var t = velho.transform;
            var novo = Object.Instantiate(prefab, t.position, t.rotation, t.parent);
            novo.name = velho.name;
            novo.tag = velho.tag;
            if (novo.scene != cena && novo.transform.parent == null) SceneManager.MoveGameObjectToScene(novo, cena);

            var mapa = new Dictionary<Object, Object>();
            Mapear(velho.transform, novo.transform, mapa);

            foreach (var raiz in cena.GetRootGameObjects())
                foreach (var mb in raiz.GetComponentsInChildren<MonoBehaviour>(true))
                {
                    if (mb == null || mb.transform.IsChildOf(t) || mb.transform.IsChildOf(novo.transform)) continue;
                    Religar(mb, mapa, velho.transform, novo);
                }

            velho.SetActive(false);
            Object.Destroy(velho);
            return novo;
        }

        // Faz corresponder objetos e componentes do kart velho aos do novo (pelo caminho na hierarquia).
        static void Mapear(Transform a, Transform b, Dictionary<Object, Object> mapa)
        {
            mapa[a] = b;
            mapa[a.gameObject] = b.gameObject;
            foreach (var c in a.GetComponents<Component>())
            {
                if (c == null || c is Transform) continue;
                var cb = b.GetComponent(c.GetType());
                if (cb != null) mapa[c] = cb;
            }
            for (int i = 0; i < a.childCount; i++)
            {
                var filho = a.GetChild(i);
                var outro = b.Find(filho.name);
                if (outro != null) Mapear(filho, outro, mapa);
            }
        }

        static Object Novo(Object v, Dictionary<Object, Object> mapa, Transform velho, GameObject novo)
        {
            if (v == null) return null;
            Object r;
            if (mapa.TryGetValue(v, out r)) return r;
            // não tem par: usa a raiz do kart novo (ou o mesmo componente na raiz)
            var go = v as GameObject;
            if (go != null && go.transform.IsChildOf(velho)) return novo;
            var tr = v as Transform;
            if (tr != null && tr.IsChildOf(velho)) return novo.transform;
            var comp = v as Component;
            if (comp != null && comp.transform.IsChildOf(velho)) return novo.GetComponentInChildren(comp.GetType(), true);
            return v;
        }

        static void Religar(MonoBehaviour mb, Dictionary<Object, Object> mapa, Transform velho, GameObject novo)
        {
            const BindingFlags F = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.DeclaredOnly;
            for (var tipo = mb.GetType(); tipo != null && tipo != typeof(MonoBehaviour); tipo = tipo.BaseType)
            {
                foreach (var f in tipo.GetFields(F))
                {
                    if (!typeof(Object).IsAssignableFrom(f.FieldType)) continue;
                    var v = f.GetValue(mb) as Object;
                    if (v == null) continue;
                    var n = Novo(v, mapa, velho, novo);
                    if (n != v && n != null && f.FieldType.IsInstanceOfType(n)) f.SetValue(mb, n);
                }
                // câmaras do Cinemachine: usar as propriedades Follow / LookAt
                foreach (var nome in new[] { "Follow", "LookAt" })
                {
                    var p = tipo.GetProperty(nome, BindingFlags.Instance | BindingFlags.Public | BindingFlags.DeclaredOnly);
                    if (p == null || !p.CanWrite || p.PropertyType != typeof(Transform)) continue;
                    var v = p.GetValue(mb) as Transform;
                    if (v == null) continue;
                    var n = Novo(v, mapa, velho, novo) as Transform;
                    if (n != null && n != v) p.SetValue(mb, n);
                }
            }
        }
    }
}
