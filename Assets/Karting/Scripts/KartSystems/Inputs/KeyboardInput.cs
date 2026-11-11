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

        public override InputData GenerateInput() {
            var d = Ler();
            return Assistencia != null ? Assistencia(this, d) : d;
        }

        InputData Ler() {
            if (Jogador == 1)
            {
                return new InputData
                {
                    Accelerate = Input.GetKey(KeyCode.W),
                    Brake = Input.GetKey(KeyCode.S),
                    TurnInput = Eixo(KeyCode.A, KeyCode.D)
                };
            }
            if (Jogador == 2)
            {
                return new InputData
                {
                    Accelerate = Input.GetKey(KeyCode.UpArrow),
                    Brake = Input.GetKey(KeyCode.DownArrow),
                    TurnInput = Eixo(KeyCode.LeftArrow, KeyCode.RightArrow)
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
