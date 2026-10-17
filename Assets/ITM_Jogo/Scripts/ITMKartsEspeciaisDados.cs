// GERADO por itmgen/carros/emitir.py — não editar à mão (mudar super.py / tacho.py e voltar a gerar).
namespace ITMJogo
{
    public static partial class ITMKartsEspeciais
    {
        // ---- supercarro: perfis (z, valor) em cm, no referencial do kart clássico
        public static readonly float[] SuperYS = { -110f, 38f, -95f, 43f, -70f, 46f, -32f, 46f, -26f, 44f, 30f, 44f, 40f, 43f, 55f, 41f, 80f, 37f, 100f, 30f, 108f, 24f };
        public static readonly float[] SuperYT = { -110f, 44f, -95f, 52f, -70f, 57f, -45f, 60f, -34f, 58f, -27f, 46.5f, 30f, 46.5f, 40f, 49f, 55f, 45.5f, 80f, 39.5f, 100f, 31f, 108f, 24.5f };
        public static readonly float[] SuperHW = { -110f, 47f, -100f, 53f, -90f, 56f, 85f, 56f, 97f, 52f, 104f, 46f, 108f, 40f };
        public static readonly float[] SuperYB = { -110f, 17f, -100f, 10f, 100f, 10f, 108f, 15f };
        public static readonly float[] SuperRodas = { 58.6f, 13.4f, 18.5f, -68.1f, 16.3f, 20.5f };
        public static readonly Det[] SuperDet =
        {
            new Det("Cube", "ParaBrisas", 0f, 58.5f, 32f, -35f, 0f, 0f, 82f, 28f, 1.2f, "vidro"),
            new Det("Cube", "MolduraTopo", 0f, 70f, 24.5f, 0f, 0f, 0f, 84f, 3f, 3f, "preto"),
            new Det("Cube", "Pilar", -41f, 58.5f, 32f, -35f, 0f, 0f, 3f, 28f, 3f, "preto"),
            new Det("Cube", "Pilar", 41f, 58.5f, 32f, -35f, 0f, 0f, 3f, 28f, 3f, "preto"),
            new Det("Sphere", "Bossa", -22f, 57.44f, -58f, -9f, 0f, 0f, 17f, 11f, 62f, "corpo"),
            new Det("Sphere", "Bossa", 22f, 57.44f, -58f, -9f, 0f, 0f, 17f, 11f, 62f, "corpo"),
            new Det("Cube", "Grelha", 0f, 58.84f, -58f, 0f, 0f, 0f, 26f, 1.2f, 4f, "preto"),
            new Det("Cube", "Grelha", 0f, 57.88f, -66f, 0f, 0f, 0f, 26f, 1.2f, 4f, "preto"),
            new Det("Cube", "Grelha", 0f, 56.6f, -74f, 0f, 0f, 0f, 26f, 1.2f, 4f, "preto"),
            new Det("Cube", "Grelha", 0f, 55f, -82f, 0f, 0f, 0f, 26f, 1.2f, 4f, "preto"),
            new Det("Cube", "FarolCaixa", -39f, 33.05f, 93f, 0f, -18f, 0f, 19f, 3.4f, 6f, "preto"),
            new Det("Cube", "Farol", -39f, 33.55f, 94f, 0f, -18f, 0f, 16f, 1.6f, 5.4f, "farol"),
            new Det("Cube", "FarolY", -44f, 31.25f, 95f, 0f, -18f, -35f, 8f, 1.4f, 4f, "farol"),
            new Det("Cube", "Entrada", -31f, 18f, 104.5f, 0f, -16f, 0f, 26f, 10f, 6f, "preto"),
            new Det("Cube", "FarolCaixa", 39f, 33.05f, 93f, 0f, 18f, 0f, 19f, 3.4f, 6f, "preto"),
            new Det("Cube", "Farol", 39f, 33.55f, 94f, 0f, 18f, 0f, 16f, 1.6f, 5.4f, "farol"),
            new Det("Cube", "FarolY", 44f, 31.25f, 95f, 0f, 18f, 35f, 8f, 1.4f, 4f, "farol"),
            new Det("Cube", "Entrada", 31f, 18f, 104.5f, 0f, 16f, 0f, 26f, 10f, 6f, "preto"),
            new Det("Cube", "Grelha", 0f, 15f, 106.5f, 0f, 0f, 0f, 30f, 6f, 4f, "preto"),
            new Det("Cube", "Splitter", 0f, 9.5f, 103f, 0f, 0f, 0f, 100f, 1.5f, 12f, "carbono"),
            new Det("Cube", "EntradaLado", -56.3f, 30f, -36f, -14f, 0f, 0f, 1f, 9f, 24f, "preto"),
            new Det("Cube", "Embaladeira", -56.6f, 12f, -4f, 0f, 0f, 0f, 2f, 4f, 84f, "carbono"),
            new Det("Cube", "EspelhoBraco", -49f, 49f, 33f, 0f, 0f, 0f, 9f, 1.5f, 1.5f, "preto"),
            new Det("Cube", "Espelho", -54.5f, 51f, 33f, 0f, 0f, 0f, 6f, 5f, 8f, "corpo"),
            new Det("Cube", "EntradaLado", 56.3f, 30f, -36f, -14f, 0f, 0f, 1f, 9f, 24f, "preto"),
            new Det("Cube", "Embaladeira", 56.6f, 12f, -4f, 0f, 0f, 0f, 2f, 4f, 84f, "carbono"),
            new Det("Cube", "EspelhoBraco", 49f, 49f, 33f, 0f, 0f, 0f, 9f, 1.5f, 1.5f, "preto"),
            new Det("Cube", "Espelho", 54.5f, 51f, 33f, 0f, 0f, 0f, 6f, 5f, 8f, "corpo"),
            new Det("Cube", "Farolim", -36f, 37.5f, -110.4f, 0f, 0f, -8f, 24f, 3f, 2f, "traseira"),
            new Det("Cylinder", "Escape", -12f, 23f, -110.5f, 90f, 0f, 0f, 9f, 3f, 9f, "cromado"),
            new Det("Cylinder", "EscapeDentro", -12f, 23f, -113.6f, 90f, 0f, 0f, 6.5f, 0.2f, 6.5f, "preto"),
            new Det("Cube", "AsaSuporte", -30f, 55f, -100f, 0f, 0f, 0f, 3f, 14f, 6f, "carbono"),
            new Det("Cube", "AsaLado", -56f, 61f, -102f, 0f, 0f, 0f, 2f, 8f, 18f, "carbono"),
            new Det("Cube", "Farolim", 36f, 37.5f, -110.4f, 0f, 0f, 8f, 24f, 3f, 2f, "traseira"),
            new Det("Cylinder", "Escape", 12f, 23f, -110.5f, 90f, 0f, 0f, 9f, 3f, 9f, "cromado"),
            new Det("Cylinder", "EscapeDentro", 12f, 23f, -113.6f, 90f, 0f, 0f, 6.5f, 0.2f, 6.5f, "preto"),
            new Det("Cube", "AsaSuporte", 30f, 55f, -100f, 0f, 0f, 0f, 3f, 14f, 6f, "carbono"),
            new Det("Cube", "AsaLado", 56f, 61f, -102f, 0f, 0f, 0f, 2f, 8f, 18f, "carbono"),
            new Det("Cube", "GrelhaTras", 0f, 29f, -110.6f, 0f, 0f, 0f, 84f, 12f, 1.5f, "preto"),
            new Det("Cube", "Difusor", -30f, 13f, -107f, 0f, 0f, 0f, 1.5f, 7f, 10f, "carbono"),
            new Det("Cube", "Difusor", -15f, 13f, -107f, 0f, 0f, 0f, 1.5f, 7f, 10f, "carbono"),
            new Det("Cube", "Difusor", 0f, 13f, -107f, 0f, 0f, 0f, 1.5f, 7f, 10f, "carbono"),
            new Det("Cube", "Difusor", 15f, 13f, -107f, 0f, 0f, 0f, 1.5f, 7f, 10f, "carbono"),
            new Det("Cube", "Difusor", 30f, 13f, -107f, 0f, 0f, 0f, 1.5f, 7f, 10f, "carbono"),
            new Det("Cube", "Asa", 0f, 62.5f, -102f, 6f, 0f, 0f, 112f, 2f, 16f, "carbono"),
            new Det("Cube", "Habitaculo", 0f, 46.9f, 2f, 0f, 0f, 0f, 84f, 1.2f, 54f, "preto"),
            new Det("Cylinder", "Volante", 0f, 55f, 20f, 60f, 0f, 0f, 24f, 1f, 24f, "preto"),
            new Det("Cylinder", "VolanteCentro", 0f, 55.3f, 19.6f, 60f, 0f, 0f, 7f, 1.3f, 7f, "corpo"),
            new Det("Quad", "LogoCapo", 0f, 42.73f, 68f, 76.5f, 0f, 0f, 34f, 17f, 1f, "logo"),
        };
        // ---- carro-tacho
        public const float TachoZ = -12f;
        public static readonly float[] TachoPerfil = { 0f, 12f, 50f, 12f, 55f, 13.5f, 58f, 17f, 58f, 43f, 59f, 45.5f, 61f, 47f, 60.5f, 49f, 58.5f, 49.2f, 57f, 47.5f, 56.6f, 44f, 40f, 44f };
        public static readonly float[] TampaPerfil = { 0f, -0.6f, 41f, -0.6f, 41f, 0.3f, 38f, 1.2f, 28f, 3.4f, 14f, 5.2f, 5f, 6f, 4f, 7.4f, 0f, 7.5f };
        public static readonly Det[] TachoDet =
        {
            new Det("Cylinder", "Molho", 0f, 44.2f, -12f, 0f, 0f, 0f, 114f, 0.3f, 114f, "molho"),
            new Det("Sphere", "Bolha", -20f, 44.4f, -2f, 0f, 0f, 0f, 7f, 3.5f, 7f, "molho2"),
            new Det("Sphere", "Bolha", 30f, 44.4f, -17f, 0f, 0f, 0f, 5f, 2.5f, 5f, "molho2"),
            new Det("Sphere", "Bolha", -35f, 44.4f, -42f, 0f, 0f, 0f, 6f, 3f, 6f, "molho2"),
            new Det("Sphere", "Bolha", 10f, 44.4f, -57f, 0f, 0f, 0f, 4f, 2f, 4f, "molho2"),
            new Det("Sphere", "Bolha", 40f, 44.4f, 3f, 0f, 0f, 0f, 4f, 2f, 4f, "molho2"),
            new Det("Cylinder", "OvoClara", 24f, 44.6f, -46f, 0f, 25f, 0f, 24f, 0.5f, 18f, "ovo"),
            new Det("Sphere", "OvoGema", 26f, 45.2f, -45f, 0f, 0f, 0f, 8.5f, 4f, 8.5f, "gema"),
            new Det("Cube", "Pega", -69f, 42f, -12f, 0f, 0f, 0f, 8f, 4f, 22f, "baquelite"),
            new Det("Cube", "PegaSuporte", -63f, 42f, -20f, 0f, 0f, 0f, 8f, 3f, 3f, "tacho"),
            new Det("Cube", "PegaSuporte", -63f, 42f, -4f, 0f, 0f, 0f, 8f, 3f, 3f, "tacho"),
            new Det("Quad", "Logo", -58.9f, 29f, -12f, 0f, 90f, 0f, 30f, 15f, 1f, "logo"),
            new Det("Cylinder", "SuporteTampa", -22f, 56f, -80f, -35f, 0f, 0f, 2.4f, 12f, 2.4f, "tacho"),
            new Det("Cube", "Pega", 69f, 42f, -12f, 0f, 0f, 0f, 8f, 4f, 22f, "baquelite"),
            new Det("Cube", "PegaSuporte", 63f, 42f, -20f, 0f, 0f, 0f, 8f, 3f, 3f, "tacho"),
            new Det("Cube", "PegaSuporte", 63f, 42f, -4f, 0f, 0f, 0f, 8f, 3f, 3f, "tacho"),
            new Det("Quad", "Logo", 58.9f, 29f, -12f, 0f, -90f, 0f, 30f, 15f, 1f, "logo"),
            new Det("Cylinder", "SuporteTampa", 22f, 56f, -80f, -35f, 0f, 0f, 2.4f, 12f, 2.4f, "tacho"),
            new Det("Sphere", "TampaPega", 0f, 68f, -95f, -70f, 0f, 0f, 10f, 6f, 10f, "baquelite"),
            new Det("Cube", "ColherCabo", 0f, 40f, 40f, -14f, 0f, 0f, 5f, 3f, 58f, "madeira"),
            new Det("Sphere", "ColherConcha", 0f, 30f, 76f, -10f, 0f, 0f, 24f, 6f, 30f, "madeira"),
            new Det("Cube", "Paraquedas", 0f, 12f, 70f, 0f, 0f, 0f, 70f, 3f, 8f, "baquelite"),
            new Det("Cylinder", "Volante", 0f, 55f, 20f, 60f, 0f, 0f, 24f, 1f, 24f, "baquelite"),
            new Det("Cylinder", "VolanteCentro", 0f, 55.3f, 19.6f, 60f, 0f, 0f, 7f, 1.3f, 7f, "molho"),
        };
    }
}
