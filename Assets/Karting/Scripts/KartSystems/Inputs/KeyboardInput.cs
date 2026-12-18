using UnityEngine;

namespace KartGame.KartSystems {

    public class KeyboardInput : BaseInput
    {
        public string TurnInputName = "Horizontal";
        public string AccelerateButtonName = "Accelerate";
        public string BrakeButtonName = "Brake";

        // ITM Kart (multijogador local): 0 = teclado todo e comando; 1 = só WASD; 2 = só setas
        [System.NonSerialized] public int Jogador = 0;

        static float Eixo(KeyCode menos, KeyCode mais)
        {
            return (Input.GetKey(mais) ? 1f : 0f) - (Input.GetKey(menos) ? 1f : 0f);
        }

        // ITM Kart v0.9o: CONDUÇÃO ASSISTIDA (o ITMAssistencia liga isto quando a opção está ligada)
        public static System.Func<KeyboardInput, InputData, InputData> Assistencia;

        // ITM Kart REMAKE: modo ESPELHO (a imagem fica ao contrário, por isso a direção também)
        public static bool Espelho;

        public override InputData GenerateInput() {
            var d = Ler();
            if (Espelho) d.TurnInput = -d.TurnInput;
            return Assistencia != null ? Assistencia(this, d) : d;
        }

        InputData Ler() {
            if (Jogador == 1)
            {
                return new InputData
                {
                    // V2: 2 comandos — o jogador 1 também conduz com o COMANDO 1 (A acelera, X trava, manípulo esquerdo vira)
                    // REMAKE: teclas à escolha (ITMTeclas)
                    Accelerate = ITMTeclas.Tem(1, ITMTeclas.Acao.Acelerar) || Input.GetKey(KeyCode.Joystick1Button0),
                    Brake = ITMTeclas.Tem(1, ITMTeclas.Acao.Travar) || Input.GetKey(KeyCode.Joystick1Button2),
                    TurnInput = Mathf.Clamp(ITMTeclas.Eixo(1) + Input.GetAxis("J1 Horizontal"), -1f, 1f)
                };
            }
            if (Jogador == 2)
            {
                return new InputData
                {
                    // V2: o jogador 2 conduz com as setas ou com o COMANDO 2
                    Accelerate = ITMTeclas.Tem(2, ITMTeclas.Acao.Acelerar) || Input.GetKey(KeyCode.Joystick2Button0),
                    Brake = ITMTeclas.Tem(2, ITMTeclas.Acao.Travar) || Input.GetKey(KeyCode.Joystick2Button2),
                    TurnInput = Mathf.Clamp(ITMTeclas.Eixo(2) + Input.GetAxis("J2 Horizontal"), -1f, 1f)
                };
            }
            return new InputData
            {
                Accelerate = Input.GetButton(AccelerateButtonName),
                Brake = Input.GetButton(BrakeButtonName),
                TurnInput = Input.GetAxis("Horizontal")
            };
        }
    }
}
