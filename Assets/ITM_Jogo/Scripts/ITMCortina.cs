using System.Collections;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace ITMJogo
{
    // 25/12: PASSAGENS SUAVES. Nenhuma cena entra "a seco": o ecrã fecha para azul-escuro (0,18 s), muda por trás e volta a abrir (0,40 s).
    //  - Cena("X")    muda de cena;            - Fazer(ação)  faz a ação com o ecrã tapado (galpão, janelas que mudam a cena toda);
    //  - Tapar()      para corrotinas: espera que feche e abre sozinha a seguir (pódio);
    //  - Abrir()      só a parte de abrir (janelas que se trocam na mesma cena).
    public class ITMCortina : MonoBehaviour
    {
        const float Fecha = 0.18f, Abre = 0.40f;
        static ITMCortina eu;
        Canvas cv; Image pano; float a; int espera = -1; float presa; bool aFechar; System.Action meio; float abreEm = Abre;

        static ITMCortina Eu()
        {
            if (eu != null) return eu;
            var go = new GameObject("ITM Cortina"); DontDestroyOnLoad(go); eu = go.AddComponent<ITMCortina>();
            eu.cv = go.AddComponent<Canvas>(); eu.cv.renderMode = RenderMode.ScreenSpaceOverlay; eu.cv.sortingOrder = 32000; go.AddComponent<GraphicRaycaster>();
            var p = new GameObject("Pano").AddComponent<Image>(); p.transform.SetParent(go.transform, false); p.color = new Color(0.047f, 0.055f, 0.137f, 0f);
            p.rectTransform.anchorMin = Vector2.zero; p.rectTransform.anchorMax = Vector2.one; p.rectTransform.offsetMin = p.rectTransform.offsetMax = Vector2.zero; eu.pano = p; eu.Pintar();
            return eu;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Ligar() { eu = null; SceneManager.sceneLoaded -= Entrou; SceneManager.sceneLoaded += Entrou; }
        static void Entrou(Scene s, LoadSceneMode m) { if (m == LoadSceneMode.Single) Eu().Aberta(3, Abre); }

        void Pintar() { var c = pano.color; c.a = Mathf.SmoothStep(0f, 1f, a); pano.color = c; pano.raycastTarget = a > 0.5f || aFechar; cv.enabled = a > 0.001f || aFechar; }
        // fica tapado mais n fotogramas (os primeiros de uma cena são lentos e mostram coisas a aparecer) e depois abre
        void Aberta(int n, float tempo) { a = 1f; aFechar = false; meio = null; presa = 0f; espera = n; abreEm = tempo; Pintar(); }

        void Update()
        {
            float dt = Mathf.Min(Time.unscaledDeltaTime, 0.034f);
            if (aFechar)
            {
                a = Mathf.MoveTowards(a, 1f, dt / Fecha);
                if (a >= 1f && meio != null) { var m = meio; meio = null; aFechar = false; espera = 3; presa = 0f; abreEm = Abre; Pintar(); m(); return; }
                if (a >= 1f && meio == null) { aFechar = false; espera = 4; abreEm = Abre; }
            }
            else if (espera > 0) espera--;
            else if (espera < 0 && a >= 1f) { presa += dt; if (presa > 8f) espera = 0; }   // à espera da cena nova; nunca fica preso
            else if (a > 0f) a = Mathf.MoveTowards(a, 0f, dt / abreEm);
            Pintar();
        }

        public static bool AMudar { get { return eu != null && eu.aFechar && eu.meio != null; } }

        public static void Fazer(System.Action acao)
        {
            var e = Eu(); if (acao == null || e.meio != null) return;       // um pedido de cada vez (dois cliques seguidos não mudam duas vezes)
            e.meio = acao; e.aFechar = true; e.Pintar();
        }
        public static void Cena(string nome) { Fazer(() => { eu.espera = -1; SceneManager.LoadScene(nome); }); }
        public static IEnumerator Tapar(bool segura = false)
        {
            var e = Eu(); if (e.meio != null) yield break; e.aFechar = true; e.Pintar(); float t = 0f;
            while (e.a < 1f && t < 1f) { t += Time.unscaledDeltaTime; yield return null; }
            if (segura) { e.aFechar = false; e.espera = -1; e.presa = 0f; }
        }
        public static void Abrir(float tempo = 0.28f) { var e = Eu(); if (e.meio == null) e.Aberta(1, tempo); }
    }
}
