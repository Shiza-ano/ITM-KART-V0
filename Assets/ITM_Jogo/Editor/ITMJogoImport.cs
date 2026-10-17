using System.IO;
using UnityEditor;
using UnityEngine;

namespace ITMJogo.Editor
{
    // Importa automaticamente as imagens do ITM com as definições certas:
    //  - as da interface (Resources/ITM_UI) como Sprite, sem mipmaps e com as bordas para esticar;
    //  - as texturas da favela a repetir (tiling).
    class ITMJogoImport : AssetPostprocessor
    {
        void OnPreprocessTexture()
        {
            string p = assetPath.Replace('\\', '/');
            var ti = (TextureImporter)assetImporter;

            if (p.Contains("/ITM_Jogo/Resources/ITM_UI/"))
            {
                ti.textureType = TextureImporterType.Sprite;
                ti.spriteImportMode = SpriteImportMode.Single;
                ti.mipmapEnabled = false;
                ti.alphaIsTransparency = true;
                ti.npotScale = TextureImporterNPOTScale.None;
                ti.wrapMode = TextureWrapMode.Clamp;
                ti.maxTextureSize = 2048;
                bool fundo = p.Contains("/Fundos/") || p.Contains("/Cartas/");
                ti.textureCompression = fundo ? TextureImporterCompression.CompressedHQ : TextureImporterCompression.Uncompressed;
                Vector4 b = ITMUI.Borda(Path.GetFileNameWithoutExtension(p));
                if (b != Vector4.zero)
                {
                    var s = new TextureImporterSettings();
                    ti.ReadTextureSettings(s);
                    s.spriteMeshType = SpriteMeshType.FullRect;
                    ti.SetTextureSettings(s);
                    ti.spriteBorder = b;
                }
            }
            else if (p.Contains("/ITM_Jogo/Favela/Texturas/"))
            {
                ti.textureType = TextureImporterType.Default;
                ti.alphaIsTransparency = true;
                ti.mipmapEnabled = true;
                ti.wrapMode = TextureWrapMode.Repeat;
                ti.anisoLevel = 4;
                ti.textureCompression = TextureImporterCompression.CompressedHQ;
            }
        }
    }
}
