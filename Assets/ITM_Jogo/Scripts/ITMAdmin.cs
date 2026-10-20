using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace ITMJogo
{
    // Comandos de admin ESCONDIDOS (só funcionam no menu principal, com CTRL + SHIFT + ALT seguros):
    //   CTRL+SHIFT+ALT+J  João o Sujo com tudo (comprado, maestria 5 com as recompensas, versão prateada)
    //   CTRL+SHIFT+ALT+E  ver os 30 emotes exclusivos (cada um com a sua personagem)
    //   CTRL+SHIFT+ALT+M  mudar o número de moedas
    //   CTRL+SHIFT+ALT+T  título de admin brilhante (só para o jogador 1)
    // Não aparecem em lado nenhum do jogo.
    public static class ITMAdmin
    {
        static bool Combo()
        {
            return (Input.GetKey(KeyCode.LeftControl) || Input.GetKey(KeyCode.RightControl))
                && (Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift))
                && (Input.GetKey(KeyCode.LeftAlt) || Input.GetKey(KeyCode.RightAlt) || Input.GetKey(KeyCode.AltGr));
        }

        // devolve o ecrã aberto (emotes / moedas) ou null
        public static RectTransform Verificar()
        {
            if (!Combo()) return null;
            if (Input.GetKeyDown(KeyCode.J)) { JoaoSujoTudo(); return null; }
            if (Input.GetKeyDown(KeyCode.T)) { TituloAdmin(); return null; }
            if (Input.GetKeyDown(KeyCode.E)) return (RectTransform)ITMLojaEmotes.Abrir(true).transform;
            if (Input.GetKeyDown(KeyCode.M)) return PainelMoedas();
            return null;
        }

        static void JoaoSujoTudo()
        {
            const int id = 17;
            PlayerPrefs.SetInt("ITM_Comprado_P_" + id, 1);
            PlayerPrefs.SetInt("ITM_Prata_" + id, 1);
            ITMMaestria.Ganhar(id, ITMMaestria.XPNivel[ITMMaestria.NivelMax]);
            ITMConquistas.Verificar();
            PlayerPrefs.Save();
            ITMAvisos.Mostrar("ADMIN", "João o Sujo: tudo desbloqueado (maestria 5, prateado e dourado)", ITMUI.Hex("7FE7FF"));
        }

        static void TituloAdmin()
        {
            ITMProgresso.DesbloquearTitulo("a:1");
            ITMProgresso.EquiparTitulo(1, "a:1");
            ITMAvisos.Mostrar("ADMIN", "Título « ADMIN SUPREMO DO ITM » equipado no jogador 1", ITMUI.Amarelo);
        }

        static RectTransform PainelMoedas()
        {
            Canvas cv;
            var palco = ITMUI.NovoCanvas("UI Admin", 30, out cv);
            var escuro = ITMUI.Img(cv.transform, "Escuro", null, new Color(0.03f, 0.04f, 0.15f, 0.8f));
            ITMUI.Encher(escuro.rectTransform); escuro.raycastTarget = true; escuro.rectTransform.SetAsFirstSibling();
            var p = ITMUI.Img(palco, "Painel", "Sprites/painel", ITMUI.Azul);
            ITMUI.PosC(p.rectTransform, 960, 540, 700, 360);
            var t = ITMUI.Txt(p.transform, "T", "MOEDAS (ADMIN)", 48, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.Local(t.rectTransform, 0, 120, 640, 60);
            var fundo = ITMUI.Img(p.transform, "Campo", "Sprites/pilula", Color.white);
            ITMUI.Local(fundo.rectTransform, 0, 20, 500, 76);
            fundo.pixelsPerUnitMultiplier = 2f; fundo.raycastTarget = true;
            var tx = ITMUI.Txt(fundo.transform, "Texto", "", 44, ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
            ITMUI.Encher(tx.rectTransform); tx.supportRichText = false;
            var campo = fundo.gameObject.AddComponent<InputField>();
            campo.textComponent = tx;
            campo.contentType = InputField.ContentType.IntegerNumber;
            campo.characterLimit = 9;
            campo.targetGraphic = fundo;
            campo.text = ITMLoja.Moedas.ToString();
            var raiz = cv.gameObject;
            System.Action aplicar = () =>
            {
                int n;
                if (int.TryParse(campo.text, out n)) { ITMLoja.DefinirMoedas(Mathf.Max(0, n)); ITMAvisos.Mostrar("ADMIN", "Carteira: " + ITMLoja.Moedas + " moedas", ITMUI.Amarelo); }
                Object.Destroy(raiz);
            };
            var ok = ITMUI.Botao(p.transform, "OK", "Sprites/hexagono", ITMUI.Laranja, "GUARDAR", 36, ITMUI.AzulEscuro, aplicar);
            ITMUI.Local((RectTransform)ok.transform, -130, -110, 240, 70);
            var sair = ITMUI.Botao(p.transform, "Sair", "Sprites/hexagono", ITMUI.Azul, "SAIR", 36, Color.white, () => Object.Destroy(raiz));
            ITMUI.Local((RectTransform)sair.transform, 130, -110, 240, 70);
            if (EventSystem.current != null) EventSystem.current.SetSelectedGameObject(fundo.gameObject);
            campo.ActivateInputField();
            return (RectTransform)cv.transform;
        }
    }
}
