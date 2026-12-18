import os, json, uuid, glob
P = '/home/claude/itm-kart-v0/Assets'
info = json.load(open('/tmp/rec/info.json')); modelos = json.load(open('/tmp/rec/modelos.json'))
def guid(s): return uuid.uuid5(uuid.NAMESPACE_URL, 'itm-remake/' + s).hex
def folder_meta(path):
    m = path + '.meta'
    if not os.path.exists(m): open(m, 'w').write('fileFormatVersion: 2\nguid: %s\nfolderAsset: yes\nDefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n' % guid('pasta/' + os.path.relpath(path, P)))
def pastas(path):
    os.makedirs(path, exist_ok=True)
    rel = os.path.relpath(path, P).split(os.sep); cur = P
    for r in rel: cur = os.path.join(cur, r); folder_meta(cur)
def tex_meta(f, tipo=0, srgb=1, maxs=2048, alfa=False, wrapV=-1, mips=1):
    open(f + '.meta', 'w').write(f'''fileFormatVersion: 2
guid: {guid('tex/' + os.path.relpath(f, P))}
TextureImporter:
  internalIDToNameTable: []
  externalObjects: {{}}
  serializedVersion: 13
  mipmaps:
    mipMapMode: 0
    enableMipMap: {mips}
    sRGBTexture: {srgb}
    linearTexture: 0
  bumpmap:
    convertToNormalMap: 0
  isReadable: 0
  textureFormat: 1
  maxTextureSize: {maxs}
  textureSettings:
    serializedVersion: 2
    filterMode: 1
    aniso: 4
    mipBias: 0
    wrapU: 0
    wrapV: {0 if wrapV == -1 else wrapV}
    wrapW: 0
  nPOTScale: 1
  alphaUsage: 1
  alphaIsTransparency: {1 if alfa else 0}
  textureType: {tipo}
  textureShape: 1
  platformSettings:
  - serializedVersion: 4
    buildTarget: DefaultTexturePlatform
    maxTextureSize: {maxs}
    resizeAlgorithm: 0
    textureFormat: -1
    textureCompression: 1
    compressionQuality: 50
    crunchedCompression: 0
    overridden: 0
  userData: 
  assetBundleName: 
  assetBundleVariant: 
''')
    return guid('tex/' + os.path.relpath(f, P))
def tex(g, fid=2800000): return '{fileID: %d, guid: %s, type: 3}' % (fid, g) if g else '{fileID: 0}'
def mat(nome, path, base, nor, ms, alt, tile, alfa, smooth_scale=1.0):
    kw = ['_NORMALMAP', '_METALLICSPECGLOSSMAP'] + (['_PARALLAXMAP'] if alt else []) + (['_ALPHATEST_ON'] if alfa else [])
    texs = dict(_BaseMap=base, _MainTex=base, _BumpMap=nor, _MetallicGlossMap=ms, _ParallaxMap=alt)
    te = ''
    for k in ['_BaseMap', '_BumpMap', '_DetailAlbedoMap', '_DetailMask', '_DetailNormalMap', '_EmissionMap', '_MainTex', '_MetallicGlossMap', '_OcclusionMap', '_ParallaxMap', '_SpecGlossMap']:
        t = tile if k in ('_BaseMap', '_MainTex') else 1
        te += f'''    - {k}:
        m_Texture: {tex(texs.get(k))}
        m_Scale: {{x: {t}, y: {t}}}
        m_Offset: {{x: 0, y: 0}}
'''
    fl = dict(_AlphaClip=1 if alfa else 0, _AlphaToMask=0, _Blend=0, _BlendModePreserveSpecular=1, _BumpScale=1, _ClearCoatMask=0, _ClearCoatSmoothness=0,
              _Cull=0 if alfa else 2, _Cutoff=0.5, _DetailAlbedoMapScale=1, _DetailNormalMapScale=1, _DstBlend=0, _DstBlendAlpha=0, _EnvironmentReflections=1,
              _GlossMapScale=smooth_scale, _Glossiness=0, _GlossyReflections=0, _Metallic=0, _OcclusionStrength=1, _Parallax=0.012 if alt else 0.005, _QueueOffset=0,
              _ReceiveShadows=1, _Smoothness=smooth_scale, _SmoothnessTextureChannel=0, _SpecularHighlights=1, _SrcBlend=1, _SrcBlendAlpha=1, _Surface=0, _WorkflowMode=1, _ZWrite=1)
    fls = ''.join('    - %s: %s\n' % (k, v) for k, v in fl.items())
    g = guid('mat/' + nome)
    open(path, 'w').write(f'''%YAML 1.1
%TAG !u! tag:unity3d.com,2011:
--- !u!21 &2100000
Material:
  serializedVersion: 8
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_Name: {nome}
  m_Shader: {{fileID: 4800000, guid: 933532a4fcc9baf4fa0491de14d08ed7, type: 3}}
  m_Parent: {{fileID: 0}}
  m_ModifiedSerializedProperties: 0
  m_ValidKeywords:
{''.join('  - %s\n' % k for k in kw)}  m_InvalidKeywords: []
  m_LightmapFlags: 4
  m_EnableInstancingVariants: 1
  m_DoubleSidedGI: {1 if alfa else 0}
  m_CustomRenderQueue: {2450 if alfa else -1}
  stringTagMap:
    RenderType: {'TransparentCutout' if alfa else 'Opaque'}
  disabledShaderPasses:
  - MOTIONVECTORS
  m_LockedProperties: 
  m_SavedProperties:
    serializedVersion: 3
    m_TexEnvs:
{te}    m_Ints: []
    m_Floats:
{fls}    m_Colors:
    - _BaseColor: {{r: 1, g: 1, b: 1, a: 1}}
    - _Color: {{r: 1, g: 1, b: 1, a: 1}}
    - _EmissionColor: {{r: 0, g: 0, b: 0, a: 1}}
    - _SpecColor: {{r: 0.2, g: 0.2, b: 0.2, a: 1}}
  m_BuildTextureStacks: []
  m_AllowLocking: 1
--- !u!114 &3241907351359776782
MonoBehaviour:
  m_ObjectHideFlags: 11
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: 0}}
  m_Enabled: 1
  m_EditorHideFlags: 0
  m_Script: {{fileID: 11500000, guid: d0353a89b1f911e48b9e16bdc9f2e058, type: 3}}
  m_Name: 
  m_EditorClassIdentifier: 
  version: 10
''')
    open(path + '.meta', 'w').write('fileFormatVersion: 2\nguid: %s\nNativeFormatImporter:\n  externalObjects: {}\n  mainObjectFileID: 2100000\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n' % g)
    return g
mats = {}
for d, i in info.items():
    T = os.path.join(P, 'Textures', d); pastas(T)
    cor = glob.glob(os.path.join(T, d + '_Color.*'))[0]
    gc = tex_meta(cor, 0, 1, i['res'], i['alfa'])
    gn = tex_meta(os.path.join(T, d + '_Normal.png'), 1, 0, i['res'])
    gm = tex_meta(os.path.join(T, d + '_MetalSmooth.png'), 0, 0, i['res'])
    gh = tex_meta(os.path.join(T, d + '_Height.png'), 0, 0, 1024) if i['altura'] else None
    tile = round(1 / i['tamanho_m'], 4) if i['tamanho_m'] else 1
    M = os.path.join(P, 'Materials', 'Remake'); pastas(M)
    mats[d] = mat('M_' + d, os.path.join(M, 'M_' + d + '.mat'), gc, gn, gm, gh, tile, i['alfa'])
C = os.path.join(P, 'Textures', 'Ceus'); pastas(C)
for f in glob.glob(C + '/*.exr'): tex_meta(f, 0, 0, 2048, False, wrapV=1)
# FBX: materiais do .blend -> o nosso material (externalObjects)
for m, vs in modelos.items():
    D = os.path.join(P, 'Models', m); pastas(D)
    for base, v in vs.items():
        f = os.path.join(D, base + '.fbx')
        ext = ''.join(f'''  - first:
      type: UnityEngine:Material
      assembly: UnityEngine.CoreModule
      name: {mn}
    second: {{fileID: 2100000, guid: {mats[m]}, type: 2}}
''' for mn in v['mats'])
        open(f + '.meta', 'w').write(f'''fileFormatVersion: 2
guid: {guid('fbx/' + m + '/' + base)}
ModelImporter:
  serializedVersion: 22200
  internalIDToNameTable: []
  externalObjects:
{ext}  materials:
    materialImportMode: 1
    materialName: 0
    materialSearch: 1
    materialLocation: 1
  animations:
    importAnimation: 0
  meshes:
    globalScale: 1
    meshCompression: 0
    addColliders: 0
    useSRGBMaterialColor: 1
    importVisibility: 0
    importBlendShapes: 0
    importCameras: 0
    importLights: 0
    swapUVChannels: 0
    generateSecondaryUV: 0
    useFileUnits: 1
    keepQuads: 0
    weldVertices: 1
    bakeAxisConversion: 0
    preserveHierarchy: 0
    optimizeMeshForGPU: 1
    meshOptimizationFlags: -1
    indexFormat: 0
    secondaryUVAngleDistortion: 8
    secondaryUVAreaDistortion: 15.000001
    secondaryUVHardAngle: 88
    secondaryUVMarginMethod: 1
    secondaryUVMinLightmapResolution: 40
    secondaryUVMinObjectScale: 1
    secondaryUVPackMargin: 4
    useFileScale: 1
  tangentSpace:
    normalSmoothAngle: 60
    normalImportMode: 0
    tangentImportMode: 3
    normalCalculationMode: 4
  importAnimation: 0
  animationType: 0
  humanoidOversampling: 1
  avatarSetup: 0
  addHumanoidExtraRootOnlyWhenUsingAvatar: 1
  importBlendShapeDeformPercent: 1
  remapMaterialsIfMaterialImportModeIsNone: 0
  additionalBone: 0
  userData: 
  assetBundleName: 
  assetBundleVariant: 
''')
json.dump(mats, open('/tmp/rec/mats.json', 'w'))
print(len(mats), 'materiais')
