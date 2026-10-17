// Materiais das personagens acrescentadas (Ferramentas/personagens_extra.py).
using System.Collections.Generic;

namespace ITMPersonagens
{
    public static class ITMMateriaisExtra
    {
        public static readonly Dictionary<string, DefMaterial> Defs = new Dictionary<string, DefMaterial>
        {
            { "dt_pele", new DefMaterial("#f2c7ad", 0.45f, 0f, null, 0f, null, false) },
            { "dt_cabelo", new DefMaterial("#b8321c", 0.45f, 0f, null, 0f, null, false) },
            { "dt_cabelo_luz", new DefMaterial("#d6472a", 0.5f, 0f, null, 0f, null, false) },
            { "dt_camisola", new DefMaterial("#25305e", 0.25f, 0f, null, 0f, null, false) },
            { "dt_camisola_escura", new DefMaterial("#1a2248", 0.25f, 0f, null, 0f, null, false) },
            { "dt_calca", new DefMaterial("#2f3542", 0.25f, 0f, null, 0f, null, false) },
            { "dt_oculos", new DefMaterial("#1f1a1a", 0.7f, 0.2f, null, 0f, null, false) },
            { "dt_lente", new DefMaterial("#cfe3f2", 0.95f, 0.3f, null, 0f, null, false) },
            { "dt_labios", new DefMaterial("#c2615f", 0.5f, 0f, null, 0f, null, false) },
            { "dt_sapato", new DefMaterial("#2a2a30", 0.4f, 0f, null, 0f, null, false) },
            { "dt_estampa", new DefMaterial("#ffffff", 0.3f, 0f, null, 0f, "dt_itm", true) },
            { "dt_cordao", new DefMaterial("#e9ecf2", 0.3f, 0f, null, 0f, null, false) },
            { "fr_pao", new DefMaterial("#d9944a", 0.3f, 0f, null, 0f, null, false) },
            { "fr_pao_claro", new DefMaterial("#f0c27a", 0.25f, 0f, null, 0f, null, false) },
            { "fr_fiambre", new DefMaterial("#f09aa2", 0.45f, 0f, null, 0f, null, false) },
            { "fr_bife", new DefMaterial("#6e3b22", 0.35f, 0f, null, 0f, null, false) },
            { "fr_linguica", new DefMaterial("#a32b22", 0.55f, 0f, null, 0f, null, false) },
            { "fr_linguica_gordura", new DefMaterial("#f2c9b8", 0.4f, 0f, null, 0f, null, false) },
            { "fr_queijo", new DefMaterial("#ffcc33", 0.65f, 0f, null, 0f, null, false) },
            { "fr_molho", new DefMaterial("#cf3f17", 0.8f, 0f, null, 0f, null, false) },
            { "fr_molho_escuro", new DefMaterial("#a92e0e", 0.8f, 0f, null, 0f, null, false) },
            { "fr_clara", new DefMaterial("#fbf6ea", 0.7f, 0f, null, 0f, null, false) },
            { "fr_gema", new DefMaterial("#ffad14", 0.92f, 0f, null, 0f, null, false) },
            { "fr_luva", new DefMaterial("#fbfbf7", 0.35f, 0f, null, 0f, null, false) },
            { "fr_tenis", new DefMaterial("#e63946", 0.45f, 0f, null, 0f, null, false) },
            { "fr_perna", new DefMaterial("#e8b169", 0.3f, 0f, null, 0f, null, false) },
            { "fr_sobrancelha", new DefMaterial("#7a3f18", 0.4f, 0f, null, 0f, null, false) },
        };
    }
}
