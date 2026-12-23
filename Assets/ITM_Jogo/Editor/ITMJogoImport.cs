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
            else if (p.Contains("/Textures/Ceus/ceu_") || p.Contains("/ITM_Teste/ceu_"))
            {
                ti.mipmapEnabled = false; ti.maxTextureSize = 2048; ti.npotScale = TextureImporterNPOTScale.None;
                ti.wrapModeU = TextureWrapMode.Repeat; ti.wrapModeV = TextureWrapMode.Clamp;
                ti.textureCompression = TextureImporterCompression.CompressedHQ;   // BC7: sem riscas nos degradês
            }
            else if (p.Contains("/ITM_Shaders/"))
            {
                // dados para os shaders (não são cores): sem conversão sRGB
                ti.sRGBTexture = false; ti.alphaIsTransparency = false; ti.wrapMode = TextureWrapMode.Repeat; ti.anisoLevel = 4; ti.mipmapEnabled = true; ti.textureCompression = TextureImporterCompression.CompressedHQ;
            }
            else if (p.Contains("/ITM_Teste/kr_ta_"))
            {
                // folhas recortadas: ao longe não ficam "carecas" (a transparência mantém a mesma área nos mipmaps)
                ti.alphaIsTransparency = true; ti.mipmapEnabled = true; ti.mipMapsPreserveCoverage = true; ti.alphaTestReferenceValue = 0.4f;
                ti.wrapMode = TextureWrapMode.Repeat; ti.anisoLevel = 2;
            }
            else if (p.Contains("/ITM_Jogo/Favela/Texturas/"))
            {
                ti.textureType = TextureImporterType.Default;
                ti.alphaIsTransparency = true;
                ti.mipmapEnabled = true;
                ti.wrapMode = TextureWrapMode.Repeat;
                ti.anisoLevel = 4;
                ti.textureCompression = TextureImporterCompression.CompressedHQ;
                if (p.EndsWith("_n.png")) ti.textureType = TextureImporterType.NormalMap;   // relevo
            }
        }
    }
}
