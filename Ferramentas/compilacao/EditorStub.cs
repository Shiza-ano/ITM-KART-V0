// Stubs mínimos da API do UnityEditor, só para verificar que os scripts de Editor compilam (não fazem nada).
using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.SceneManagement;
using Object = UnityEngine.Object;

namespace UnityEditor
{
    [AttributeUsage(AttributeTargets.Method, AllowMultiple = true)]
    public class MenuItem : Attribute
    {
        public MenuItem(string itemName) { }
        public MenuItem(string itemName, bool isValidateFunction) { }
        public MenuItem(string itemName, bool isValidateFunction, int priority) { }
    }
    [AttributeUsage(AttributeTargets.Class)] public class InitializeOnLoadAttribute : Attribute { }
    [AttributeUsage(AttributeTargets.Method)] public class InitializeOnLoadMethodAttribute : Attribute { }
    [AttributeUsage(AttributeTargets.Class)] public class CustomEditor : Attribute { public CustomEditor(Type t) { } }

    [Flags] public enum ImportAssetOptions { Default = 0, ForceUpdate = 1, ForceSynchronousImport = 8, ImportRecursive = 256, DontDownloadFromCacheServer = 8192, ForceUncompressedImport = 16384 }
    [Flags] public enum StaticEditorFlags { ContributeGI = 1, OccluderStatic = 2, BatchingStatic = 4, NavigationStatic = 8, OccludeeStatic = 16, OffMeshLinkGeneration = 32, ReflectionProbeStatic = 64 }

    public static class AssetDatabase
    {
        public static T LoadAssetAtPath<T>(string path) where T : Object { return null; }
        public static Object LoadAssetAtPath(string path, Type t) { return null; }
        public static Object[] LoadAllAssetsAtPath(string path) { return new Object[0]; }
        public static void CreateAsset(Object o, string path) { }
        public static bool DeleteAsset(string path) { return true; }
        public static void SaveAssets() { }
        public static void Refresh() { }
        public static void Refresh(ImportAssetOptions o) { }
        public static bool IsValidFolder(string path) { return true; }
        public static string CreateFolder(string parent, string name) { return ""; }
        public static void ImportAsset(string path) { }
        public static void ImportAsset(string path, ImportAssetOptions o) { }
        public static string GenerateUniqueAssetPath(string path) { return path; }
        public static string GUIDToAssetPath(string guid) { return ""; }
        public static string AssetPathToGUID(string path) { return ""; }
        public static string[] FindAssets(string filter) { return new string[0]; }
        public static string[] FindAssets(string filter, string[] folders) { return new string[0]; }
        public static bool CopyAsset(string a, string b) { return true; }
        public static string MoveAsset(string a, string b) { return ""; }
        public static string GetAssetPath(Object o) { return ""; }
        public static void AddObjectToAsset(Object o, string path) { }
        public static bool TryGetGUIDAndLocalFileIdentifier(Object o, out string guid, out long localId) { guid = ""; localId = 0; return false; }
        public static void AddObjectToAsset(Object o, Object asset) { }
        public static void StartAssetEditing() { }
        public static void StopAssetEditing() { }
    }

    public static class EditorUtility
    { public static bool audioMasterMute { get; set; }
        public static string OpenFolderPanel(string title, string folder, string defaultName) { return ""; }
        public static bool DisplayDialog(string t, string m, string ok) { return true; }
        public static bool DisplayDialog(string t, string m, string ok, string cancel) { return true; }
        public static int DisplayDialogComplex(string t, string m, string ok, string cancel, string alt) { return 0; }
        public static void SetDirty(Object o) { }
        public static void DisplayProgressBar(string t, string i, float p) { }
        public static bool DisplayCancelableProgressBar(string t, string i, float p) { return false; }
        public static void ClearProgressBar() { }
        public static bool IsPersistent(Object o) { return false; }
        public static string SaveFilePanel(string t, string d, string n, string e) { return ""; }
        public static void RevealInFinder(string p) { }
    }

    public static class PrefabUtility
    {
        public static Object InstantiatePrefab(Object o) { return null; }
        public static Object InstantiatePrefab(Object o, Transform parent) { return null; }
        public static Object InstantiatePrefab(Object o, Scene s) { return null; }
        public static GameObject SaveAsPrefabAsset(GameObject g, string path) { return g; }
        public static GameObject SaveAsPrefabAsset(GameObject g, string path, out bool ok) { ok = true; return g; }
        public static GameObject SaveAsPrefabAssetAndConnect(GameObject g, string path, int mode) { return g; }
        public static void UnpackPrefabInstance(GameObject g, int a, int b) { }
        public static GameObject LoadPrefabContents(string path) { return null; }
        public static void UnloadPrefabContents(GameObject g) { }
    }

    public static class Lightmapping
    {
        public static bool Bake() { return true; }
        public static LightingSettings lightingSettings { get; set; }
        public static bool isRunning { get { return false; } }
    }
    public static class GameObjectUtility
    {
        public static void SetStaticEditorFlags(GameObject g, StaticEditorFlags f) { }
        public static StaticEditorFlags GetStaticEditorFlags(GameObject g) { return 0; }
        public static int RemoveMonoBehavioursWithMissingScript(GameObject g) { return 0; }
    }

    public static class EditorApplication
    { public static double timeSinceStartup { get { return 0; } }
        public delegate void CallbackFunction();
        public static CallbackFunction delayCall;
        public static CallbackFunction update;
        public static bool isPlayingOrWillChangePlaymode { get { return false; } }
        public static bool isPlaying { get { return false; } set { } }
        public static bool isCompiling { get { return false; } }
        public static bool isUpdating { get { return false; } }
        public static void ExecuteMenuItem(string s) { }
    }

    public static class SessionState
    {
        public static bool GetBool(string k, bool d) { return d; }
        public static void SetBool(string k, bool v) { }
        public static int GetInt(string k, int d) { return d; }
        public static void SetInt(string k, int v) { }
        public static string GetString(string k, string d) { return d; }
        public static void SetString(string k, string v) { }
    }

    public static class EditorPrefs
    {
        public static bool GetBool(string k, bool d = false) { return d; }
        public static void SetBool(string k, bool v) { }
        public static int GetInt(string k, int d = 0) { return d; }
        public static void SetInt(string k, int v) { }
        public static string GetString(string k, string d = "") { return d; }
        public static void SetString(string k, string v) { }
        public static bool HasKey(string k) { return false; }
    }

    public class EditorBuildSettingsScene
    {
        public string path; public bool enabled; public GUID guid;
        public EditorBuildSettingsScene() { }
        public EditorBuildSettingsScene(string path, bool enabled) { this.path = path; this.enabled = enabled; }
    }
    public struct GUID { }
    public static class EditorBuildSettings { public static EditorBuildSettingsScene[] scenes = new EditorBuildSettingsScene[0]; }

    public static class Selection
    {
        public static GameObject activeGameObject;
        public static Object activeObject;
        public static Object[] objects = new Object[0];
        public static GameObject[] gameObjects = new GameObject[0];
    }

    public static class Undo
    {
        public static void RecordObject(Object o, string n) { }
        public static void RegisterCreatedObjectUndo(Object o, string n) { }
        public static void DestroyObjectImmediate(Object o) { }
    }

    public class SerializedProperty
    {
        public int intValue; public long longValue; public float floatValue; public bool boolValue; public string stringValue;
        public Object objectReferenceValue; public Vector3 vector3Value; public Color colorValue; public int arraySize; public int enumValueIndex;
        public SerializedProperty FindPropertyRelative(string n) { return this; }
        public SerializedProperty GetArrayElementAtIndex(int i) { return this; }
        public void InsertArrayElementAtIndex(int i) { }
        public void DeleteArrayElementAtIndex(int i) { }
        public void ClearArray() { }
        public bool Next(bool e) { return false; }
        public string name; public string propertyPath; public string[] enumNames; public bool isArray;
        public SerializedPropertyType propertyType;
    }
    public enum SerializedPropertyType { Generic, Integer, Boolean, Float, String, Color, ObjectReference, LayerMask, Enum }
    public class SerializedObject
    {
        public SerializedObject(Object o) { }
        public SerializedObject(Object[] o) { }
        public SerializedProperty FindProperty(string n) { return new SerializedProperty(); }
        public SerializedProperty GetIterator() { return new SerializedProperty(); }
        public bool ApplyModifiedProperties() { return true; }
        public bool ApplyModifiedPropertiesWithoutUndo() { return true; }
        public void Update() { }
        public Object targetObject;
    }

    public class AssetImporter : Object
    {
        public string assetPath; public string userData;
        public static AssetImporter GetAtPath(string path) { return null; }
        public void SaveAndReimport() { }
    }
    public enum TextureImporterType { Default = 0, NormalMap = 1, GUI = 2, Sprite = 8, Cursor = 7, Cookie = 4, Lightmap = 6, SingleChannel = 10 }
    public enum TextureImporterCompression { Uncompressed = 0, Compressed = 1, CompressedHQ = 2, CompressedLQ = 3 }
    public enum TextureImporterNPOTScale { None = 0, ToNearest = 1, ToLarger = 2, ToSmaller = 3 }
    public enum SpriteImportMode { None = 0, Single = 1, Multiple = 2, Polygon = 3 }
    public enum TextureImporterAlphaSource { None = 0, FromInput = 1, FromGrayScale = 2 }
    public enum TextureImporterMipFilter { BoxFilter = 0, KaiserFilter = 1 }
    public class TextureImporterSettings
    {
        public SpriteImportMode spriteMode; public float spritePixelsPerUnit; public Vector4 spriteBorder; public SpriteMeshType spriteMeshType;
        public bool alphaIsTransparency; public bool mipmapEnabled; public FilterMode filterMode; public TextureWrapMode wrapMode;
        public Vector2 spritePivot; public int spriteAlignment; public bool readable; public TextureImporterNPOTScale npotScale;
        public TextureImporterType textureType; public bool sRGBTexture; public int aniso;
    }
    public class TextureImporterPlatformSettings
    {
        public string name; public bool overridden; public int maxTextureSize; public TextureImporterCompression textureCompression;
    }
    public class TextureImporter : AssetImporter
    {
        public TextureImporterType textureType; public TextureImporterCompression textureCompression; public TextureImporterNPOTScale npotScale;
        public SpriteImportMode spriteImportMode; public float spritePixelsPerUnit; public Vector4 spriteBorder; public Vector2 spritePivot;
        public bool alphaIsTransparency; public bool mipmapEnabled; public bool isReadable; public bool sRGBTexture; public bool crunchedCompression;
        public FilterMode filterMode; public TextureWrapMode wrapMode, wrapModeU, wrapModeV; public bool mipMapsPreserveCoverage; public float alphaTestReferenceValue; public int maxTextureSize; public int anisoLevel; public int compressionQuality;
        public TextureImporterAlphaSource alphaSource; public TextureImporterMipFilter mipmapFilter;
        public void ReadTextureSettings(TextureImporterSettings s) { }
        public void SetTextureSettings(TextureImporterSettings s) { }
        public TextureImporterPlatformSettings GetDefaultPlatformTextureSettings() { return new TextureImporterPlatformSettings(); }
        public void SetPlatformTextureSettings(TextureImporterPlatformSettings s) { }
    }
    public enum ModelImporterAnimationType { None = 0, Legacy = 1, Generic = 2, Human = 3 }
    public class ModelImporter : AssetImporter
    {
        public ModelImporterAnimationType animationType; public bool importAnimation; public float globalScale; public bool isReadable;
        public bool importBlendShapes; public bool importCameras; public bool importLights; public int materialImportMode;
    }
    public class AssetPostprocessor
    {
        public string assetPath;
        public AssetImporter assetImporter;
    }
    public class Editor : ScriptableObject
    {
        public Object target; public Object[] targets; public SerializedObject serializedObject;
        public virtual void OnInspectorGUI() { }
        public bool DrawDefaultInspector() { return true; }
    }
    public class EditorWindow : ScriptableObject
    {
        public static T GetWindow<T>() where T : EditorWindow { return null; }
        public static T GetWindow<T>(string title) where T : EditorWindow { return null; }
        public void Show() { }
        public void Close() { }
        public void Repaint() { }
        public Rect position;
        public GUIContent titleContent;
    }
}

namespace UnityEditor.SceneManagement
{
    public enum NewSceneSetup { EmptyScene = 0, DefaultGameObjects = 1 }
    public enum NewSceneMode { Single = 0, Additive = 1 }
    public enum OpenSceneMode { Single = 0, Additive = 1, AdditiveWithoutLoading = 2 }
    public static class EditorSceneManager
    {
        public static Scene NewScene(NewSceneSetup s, NewSceneMode m = NewSceneMode.Single) { return default(Scene); }
        public static Scene OpenScene(string path, OpenSceneMode m = OpenSceneMode.Single) { return default(Scene); }
        public static bool SaveScene(Scene s) { return true; }
        public static bool SaveScene(Scene s, string path) { return true; }
        public static bool SaveScene(Scene s, string path, bool asCopy) { return true; }
        public static bool SaveOpenScenes() { return true; }
        public static bool SaveCurrentModifiedScenesIfUserWantsTo() { return true; }
        public static bool MarkSceneDirty(Scene s) { return true; }
        public static bool MarkAllScenesDirty() { return true; }
        public static Scene GetActiveScene() { return default(Scene); }
        public static bool CloseScene(Scene s, bool remove) { return true; }
        public static int sceneCount { get { return 0; } }
        public static Scene GetSceneAt(int i) { return default(Scene); }
    }
}

// classes do Karting Microgame usadas pelo construtor dos mapas (fora das pastas compiladas)
public class Objective : MonoBehaviour { public string title, description; }
public class ObjectiveCompleteLaps : Objective { public int lapsToComplete; }
public class MeshCombiner : MonoBehaviour { public List<GameObject> combineParents = new List<GameObject>(); }

namespace UnityEditor
{
    public enum BuildTarget { StandaloneOSX = 2, StandaloneWindows64 = 19, WebGL = 20 }
    public enum IconKind { Any = -1, Application = 0, Settings = 1, Notification = 2, Spotlight = 3, Store = 4 }
    public enum BuildTargetGroup { Standalone = 1, WebGL = 13 }
    [Flags] public enum BuildOptions { None = 0 }
    public enum WebGLCompressionFormat { Brotli, Gzip, Disabled }
    public enum WebGLExceptionSupport { None, ExplicitlyThrownExceptionsOnly, FullWithoutStacktrace, FullWithStacktrace }
    public static class BuildPipeline
    {
        public static bool IsBuildTargetSupported(BuildTargetGroup g, BuildTarget t) { return true; }
        public static object BuildPlayer(string[] scenes, string path, BuildTarget t, BuildOptions o) { return null; }
    }
    public static class EditorUserBuildSettings
    {
        public static BuildTarget activeBuildTarget { get { return BuildTarget.WebGL; } }
        public static bool SwitchActiveBuildTarget(BuildTargetGroup g, BuildTarget t) { return true; }
        public static int overrideMaxTextureSize { get; set; }
    }
    public static class PlayerSettings
    {
        public static int defaultWebScreenWidth, defaultWebScreenHeight;
        public static string productName = "", companyName = "";
        public static void SetIcons(UnityEditor.Build.NamedBuildTarget t, Texture2D[] icons, IconKind kind) { }
        public static class WebGL
        {
            public static WebGLCompressionFormat compressionFormat;
            public static bool decompressionFallback, dataCaching;
            public static WebGLExceptionSupport exceptionSupport;
            public static int memorySize;
        }
    }
}

// System.IO.Compression.dll (o Unity traz; o mono mínimo da verificação não)
namespace System.IO.Compression
{
    public enum ZipArchiveMode { Read, Create, Update }
    public class ZipArchiveEntry { public string Name { get { return ""; } } public string FullName { get { return ""; } } public System.IO.Stream Open() { return null; } }
    public class ZipArchive : System.IDisposable
    {
        public ZipArchive(System.IO.Stream s, ZipArchiveMode m) { }
        public System.Collections.ObjectModel.ReadOnlyCollection<ZipArchiveEntry> Entries { get { return null; } }
        public ZipArchiveEntry CreateEntry(string n, CompressionLevel l) { return null; }
        public void Dispose() { }
    }
}

namespace UnityEditor.Build
{
    public struct NamedBuildTarget { public static readonly NamedBuildTarget Unknown = new NamedBuildTarget(); public static readonly NamedBuildTarget Standalone = new NamedBuildTarget(); }
}
