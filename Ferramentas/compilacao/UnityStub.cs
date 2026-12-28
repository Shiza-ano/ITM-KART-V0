// Stubs mínimos da API do Unity, só para verificar a compilação dos scripts do ITM Kart com o mcs.
// (Não é para correr: os corpos não fazem nada.)
#pragma warning disable 0067, 0649, 0169, 0414
using System;
using System.Collections;
using System.Collections.Generic;

namespace UnityEngine
{
    public class Object
    {
        public string name { get; set; }
        public HideFlags hideFlags { get; set; }
        public int GetInstanceID() { return 0; }
        public static void Destroy(Object o) { }
        public static void Destroy(Object o, float t) { }
        public static void DestroyImmediate(Object o) { }
        public static void DestroyImmediate(Object o, bool b) { }
        public static void DontDestroyOnLoad(Object o) { }
        public static T Instantiate<T>(T o) where T : Object { return o; }
        public static T Instantiate<T>(T o, Transform p) where T : Object { return o; }
        public static T Instantiate<T>(T o, Transform p, bool w) where T : Object { return o; }
        public static T Instantiate<T>(T o, Vector3 p, Quaternion r) where T : Object { return o; }
        public static T Instantiate<T>(T o, Vector3 p, Quaternion r, Transform pai) where T : Object { return o; }
        public static Object Instantiate(Object o) { return o; }
        // Unity 6: FindObjectOfType/FindObjectsOfType estão obsoletos — só existem as versões ByType
        public static T FindAnyObjectByType<T>() where T : Object { return null; }
        public static T FindAnyObjectByType<T>(FindObjectsInactive i) where T : Object { return null; }
        public static T FindFirstObjectByType<T>(FindObjectsInactive i) where T : Object { return null; }
        public static Object FindAnyObjectByType(Type t) { return null; }
        public static Object[] FindObjectsByType(Type t, FindObjectsSortMode m) { return null; }
        public static Object[] FindObjectsByType(Type t, FindObjectsInactive i, FindObjectsSortMode m) { return null; }
        public static T FindFirstObjectByType<T>() where T : Object { return null; }
        public static T[] FindObjectsByType<T>(FindObjectsSortMode m) where T : Object { return null; }
        public static T[] FindObjectsByType<T>(FindObjectsInactive i, FindObjectsSortMode m) where T : Object { return null; }
        public static implicit operator bool(Object o) { return o != null; }
        public override string ToString() { return name; }
    }
    public enum FindObjectsSortMode { None, InstanceID }
    public enum FindObjectsInactive { Exclude, Include }
    [Flags] public enum HideFlags { None = 0, HideInHierarchy = 1, HideInInspector = 2, DontSaveInEditor = 4, NotEditable = 8, DontSaveInBuild = 16, DontUnloadUnusedAsset = 32, DontSave = 52, HideAndDontSave = 61 }

    public class Component : Object
    {
        public GameObject gameObject { get { return null; } }
        public Transform transform { get { return null; } }
        public string tag { get; set; }
        public T GetComponent<T>() { return default(T); }
        public Component GetComponent(Type t) { return null; }
        public Component GetComponent(string t) { return null; }
        public T GetComponentInChildren<T>() { return default(T); }
        public T GetComponentInChildren<T>(bool i) { return default(T); }
        public Component GetComponentInChildren(Type t, bool i) { return null; }
        public Component GetComponentInChildren(Type t) { return null; }
        public T GetComponentInParent<T>() { return default(T); }
        public T[] GetComponents<T>() { return null; }
        public Component[] GetComponents(Type t) { return null; }
        public T[] GetComponentsInChildren<T>() { return null; }
        public T[] GetComponentsInChildren<T>(bool i) { return null; }
        public void GetComponentsInChildren<T>(List<T> l) { }
        public T[] GetComponentsInParent<T>() { return null; }
        public bool TryGetComponent<T>(out T c) { c = default(T); return false; }
        public bool CompareTag(string t) { return false; }
        public void SendMessage(string m) { } public void SendMessage(string m, SendMessageOptions o) { }
    }
    public class Behaviour : Component
    {
        public bool enabled { get; set; }
        public bool isActiveAndEnabled { get { return true; } }
    }
    public class MonoBehaviour : Behaviour
    {
        public Coroutine StartCoroutine(IEnumerator r) { return null; }
        public Coroutine StartCoroutine(string r) { return null; }
        public void StopCoroutine(Coroutine c) { }
        public void StopCoroutine(IEnumerator c) { }
        public void StopAllCoroutines() { }
        public void Invoke(string m, float t) { }
        public void InvokeRepeating(string m, float t, float r) { }
        public void CancelInvoke() { }
        public static void print(object o) { }
        public bool useGUILayout { get; set; }
    }
    public class ScriptableObject : Object
    {
        public static T CreateInstance<T>() where T : ScriptableObject { return null; }
        public static ScriptableObject CreateInstance(System.Type t) { return null; }
    }
    public sealed class Coroutine : YieldInstruction { }
    public class YieldInstruction { }
    public class CustomYieldInstruction : IEnumerator { public virtual bool keepWaiting { get { return false; } } public object Current { get { return null; } } public bool MoveNext() { return false; } public void Reset() { } }
    public sealed class WaitForSeconds : YieldInstruction { public WaitForSeconds(float s) { } }
    public sealed class WaitForSecondsRealtime : CustomYieldInstruction { public WaitForSecondsRealtime(float s) { } }
    public sealed class WaitForEndOfFrame : YieldInstruction { }
    public sealed class WaitForFixedUpdate : YieldInstruction { }
    public sealed class WaitUntil : CustomYieldInstruction { public WaitUntil(Func<bool> f) { } }
    public sealed class WaitWhile : CustomYieldInstruction { public WaitWhile(Func<bool> f) { } }
    public class AsyncOperation : YieldInstruction { public bool isDone; public float progress; public bool allowSceneActivation; }

    public class GameObject : Object
    {
        public GameObject() { }
        public GameObject(string n) { }
        public GameObject(string n, params Type[] c) { }
        public Transform transform { get { return null; } }
        public GameObject gameObject { get { return this; } }
        public int layer { get; set; }
        public string tag { get; set; }
        public bool activeSelf { get { return true; } }
        public bool activeInHierarchy { get { return true; } }
        public bool isStatic { get; set; }
        public SceneManagement.Scene scene { get { return default(SceneManagement.Scene); } }
        public void SetActive(bool b) { }
        public T AddComponent<T>() where T : Component { return null; }
        public Component AddComponent(Type t) { return null; }
        public T GetComponent<T>() { return default(T); }
        public Component GetComponent(Type t) { return null; }
        public T GetComponentInChildren<T>() { return default(T); }
        public T GetComponentInChildren<T>(bool i) { return default(T); }
        public T GetComponentInParent<T>() { return default(T); }
        public Component GetComponentInChildren(Type t, bool i) { return null; }
        public Component GetComponentInChildren(Type t) { return null; }
        public Component GetComponentInParent(Type t) { return null; }
        public T[] GetComponents<T>() { return null; }
        public Component[] GetComponents(Type t) { return null; }
        public T[] GetComponentsInChildren<T>() { return null; }
        public T[] GetComponentsInChildren<T>(bool i) { return null; }
        public bool TryGetComponent<T>(out T c) { c = default(T); return false; }
        public bool CompareTag(string t) { return false; }
        public static GameObject CreatePrimitive(PrimitiveType t) { return null; }
        public static GameObject Find(string n) { return null; }
        public static GameObject FindWithTag(string n) { return null; }
        public static GameObject[] FindGameObjectsWithTag(string n) { return null; }
        public void SendMessage(string m) { } public void SendMessage(string m, SendMessageOptions o) { }
    }
    public enum PrimitiveType { Sphere, Capsule, Cylinder, Cube, Plane, Quad }

    public class Transform : Component, IEnumerable
    {
        public Vector3 position { get; set; }
        public Vector3 localPosition { get; set; }
        public Quaternion rotation { get; set; }
        public Quaternion localRotation { get; set; }
        public Vector3 eulerAngles { get; set; }
        public Vector3 localEulerAngles { get; set; }
        public Vector3 localScale { get; set; }
        public Vector3 lossyScale { get { return default(Vector3); } }
        public Vector3 forward { get; set; }
        public Vector3 right { get; set; }
        public Vector3 up { get; set; }
        public Transform parent { get; set; }
        public Transform root { get { return null; } }
        public int childCount { get { return 0; } }
        public Matrix4x4 localToWorldMatrix { get { return default(Matrix4x4); } }
        public Matrix4x4 worldToLocalMatrix { get { return default(Matrix4x4); } }
        public void SetParent(Transform p) { }
        public void SetParent(Transform p, bool w) { }
        public Transform GetChild(int i) { return null; }
        public Transform Find(string n) { return null; }
        public void SetAsFirstSibling() { }
        public void SetAsLastSibling() { }
        public void SetSiblingIndex(int i) { }
        public int GetSiblingIndex() { return 0; }
        public void SetPositionAndRotation(Vector3 p, Quaternion r) { }
        public void SetLocalPositionAndRotation(Vector3 p, Quaternion r) { }
        public void Translate(Vector3 v) { }
        public void Translate(Vector3 v, Space s) { }
        public void Rotate(Vector3 e) { }
        public void Rotate(Vector3 e, Space s) { }
        public void Rotate(float x, float y, float z) { }
        public void Rotate(float x, float y, float z, Space s) { }
        public void Rotate(Vector3 axis, float ang) { }
        public void Rotate(Vector3 axis, float ang, Space s) { }
        public void RotateAround(Vector3 p, Vector3 axis, float a) { }
        public void LookAt(Transform t) { }
        public void LookAt(Vector3 p) { }
        public void LookAt(Vector3 p, Vector3 up) { }
        public Vector3 TransformPoint(float x, float y, float z) { return default; } public Vector3 TransformPoint(Vector3 p) { return p; }
        public Vector3 InverseTransformPoint(Vector3 p) { return p; }
        public Vector3 TransformDirection(Vector3 p) { return p; }
        public Vector3 InverseTransformDirection(Vector3 p) { return p; }
        public Vector3 TransformVector(Vector3 p) { return p; }
        public Vector3 InverseTransformVector(Vector3 p) { return p; }
        public bool IsChildOf(Transform t) { return false; }
        public void DetachChildren() { }
        public IEnumerator GetEnumerator() { return null; }
    }
    public static class RectTransformUtility { public static bool RectangleContainsScreenPoint(RectTransform rect, Vector2 screenPoint, Camera cam) { return false; } }
    public class RectTransform : Transform
    {
        public Vector2 anchorMin { get; set; }
        public Vector2 anchorMax { get; set; }
        public Vector2 pivot { get; set; }
        public Vector2 sizeDelta { get; set; }
        public Vector2 anchoredPosition { get; set; }
        public Vector3 anchoredPosition3D { get; set; }
        public Vector2 offsetMin { get; set; }
        public Vector2 offsetMax { get; set; }
        public Rect rect { get { return default(Rect); } }
        public void SetSizeWithCurrentAnchors(Axis a, float s) { }
        public void SetInsetAndSizeFromParentEdge(Edge e, float i, float s) { }
        public void GetWorldCorners(Vector3[] c) { }
        public enum Axis { Horizontal, Vertical }
        public enum Edge { Left, Right, Top, Bottom }
    }
    public enum Space { World, Self }

    public struct Vector2
    {
        public float x, y;
        public Vector2(float x, float y) { this.x = x; this.y = y; }
        public float this[int i] { get { return 0; } set { } }
        public static Vector2 zero, one, up, down, left, right;
        public float magnitude { get { return 0; } }
        public float sqrMagnitude { get { return 0; } }
        public Vector2 normalized { get { return this; } }
        public void Normalize() { }
        public void Set(float a, float b) { }
        public static float Distance(Vector2 a, Vector2 b) { return 0; }
        public static float Dot(Vector2 a, Vector2 b) { return 0; }
        public static float Angle(Vector2 a, Vector2 b) { return 0; }
        public static float SignedAngle(Vector2 a, Vector2 b) { return 0; }
        public static Vector2 Lerp(Vector2 a, Vector2 b, float t) { return a; }
        public static Vector2 LerpUnclamped(Vector2 a, Vector2 b, float t) { return a; }
        public static Vector2 MoveTowards(Vector2 a, Vector2 b, float t) { return a; }
        public static Vector2 Min(Vector2 a, Vector2 b) { return a; }
        public static Vector2 Max(Vector2 a, Vector2 b) { return a; }
        public static Vector2 Scale(Vector2 a, Vector2 b) { return a; }
        public static Vector2 ClampMagnitude(Vector2 a, float m) { return a; }
        public static Vector2 SmoothDamp(Vector2 a, Vector2 b, ref Vector2 v, float t) { return a; }
        public static Vector2 operator +(Vector2 a, Vector2 b) { return a; }
        public static Vector2 operator -(Vector2 a, Vector2 b) { return a; }
        public static Vector2 operator -(Vector2 a) { return a; }
        public static Vector2 operator *(Vector2 a, float b) { return a; }
        public static Vector2 operator *(float b, Vector2 a) { return a; }
        public static Vector2 operator *(Vector2 a, Vector2 b) { return a; }
        public static Vector2 operator /(Vector2 a, float b) { return a; }
        public static bool operator ==(Vector2 a, Vector2 b) { return true; }
        public static bool operator !=(Vector2 a, Vector2 b) { return false; }
        public static implicit operator Vector3(Vector2 v) { return default(Vector3); }
        public static implicit operator Vector2(Vector3 v) { return default(Vector2); }
        public override bool Equals(object o) { return false; }
        public override int GetHashCode() { return 0; }
    }
    public struct Vector2Int { public int x, y; public Vector2Int(int x, int y) { this.x = x; this.y = y; } }
    public struct Vector3Int { public int x, y, z; public Vector3Int(int x, int y, int z) { this.x = x; this.y = y; this.z = z; } public static Vector3Int RoundToInt(Vector3 v) { return default(Vector3Int); } public static Vector3Int FloorToInt(Vector3 v) { return default(Vector3Int); } public override bool Equals(object o) { return false; } public override int GetHashCode() { return 0; } public static bool operator ==(Vector3Int a, Vector3Int b) { return true; } public static bool operator !=(Vector3Int a, Vector3Int b) { return false; } public static Vector3Int operator +(Vector3Int a, Vector3Int b) { return a; } public static Vector3Int operator -(Vector3Int a, Vector3Int b) { return a; } }
    public struct Vector3
    { public string ToString(string f) { return ""; }
        public float x, y, z;
        public Vector3(float x, float y, float z) { this.x = x; this.y = y; this.z = z; }
        public Vector3(float x, float y) { this.x = x; this.y = y; this.z = 0; }
        public float this[int i] { get { return 0; } set { } }
        public static Vector3 zero, one, up, down, left, right, forward, back, positiveInfinity, negativeInfinity;
        public float magnitude { get { return 0; } }
        public float sqrMagnitude { get { return 0; } }
        public Vector3 normalized { get { return this; } }
        public void Normalize() { }
        public void Set(float a, float b, float c) { }
        public void Scale(Vector3 s) { }
        public static float Distance(Vector3 a, Vector3 b) { return 0; }
        public static float Dot(Vector3 a, Vector3 b) { return 0; }
        public static float Angle(Vector3 a, Vector3 b) { return 0; }
        public static float SignedAngle(Vector3 a, Vector3 b, Vector3 ax) { return 0; }
        public static Vector3 Cross(Vector3 a, Vector3 b) { return a; }
        public static Vector3 Lerp(Vector3 a, Vector3 b, float t) { return a; }
        public static Vector3 LerpUnclamped(Vector3 a, Vector3 b, float t) { return a; }
        public static Vector3 Slerp(Vector3 a, Vector3 b, float t) { return a; }
        public static Vector3 MoveTowards(Vector3 a, Vector3 b, float t) { return a; }
        public static Vector3 RotateTowards(Vector3 a, Vector3 b, float r, float m) { return a; }
        public static Vector3 SmoothDamp(Vector3 a, Vector3 b, ref Vector3 v, float t) { return a; }
        public static Vector3 SmoothDamp(Vector3 a, Vector3 b, ref Vector3 v, float t, float m) { return a; }
        public static Vector3 Min(Vector3 a, Vector3 b) { return a; }
        public static Vector3 Max(Vector3 a, Vector3 b) { return a; }
        public static Vector3 Scale(Vector3 a, Vector3 b) { return a; }
        public static Vector3 Project(Vector3 a, Vector3 b) { return a; }
        public static Vector3 ProjectOnPlane(Vector3 a, Vector3 b) { return a; }
        public static Vector3 Reflect(Vector3 a, Vector3 b) { return a; }
        public static Vector3 ClampMagnitude(Vector3 a, float m) { return a; }
        public static Vector3 Normalize(Vector3 a) { return a; }
        public static Vector3 operator +(Vector3 a, Vector3 b) { return a; }
        public static Vector3 operator -(Vector3 a, Vector3 b) { return a; }
        public static Vector3 operator -(Vector3 a) { return a; }
        public static Vector3 operator *(Vector3 a, float b) { return a; }
        public static Vector3 operator *(float b, Vector3 a) { return a; }
        public static Vector3 operator /(Vector3 a, float b) { return a; }
        public static bool operator ==(Vector3 a, Vector3 b) { return true; }
        public static bool operator !=(Vector3 a, Vector3 b) { return false; }
        public override bool Equals(object o) { return false; }
        public override int GetHashCode() { return 0; }
    }
    public struct Vector4
    {
        public float x, y, z, w;
        public Vector4(float x, float y, float z, float w) { this.x = x; this.y = y; this.z = z; this.w = w; }
        public static Vector4 zero, one;
        public static bool operator ==(Vector4 a, Vector4 b) { return true; }
        public static bool operator !=(Vector4 a, Vector4 b) { return false; }
        public static implicit operator Vector4(Vector3 v) { return default(Vector4); }
        public static implicit operator Vector3(Vector4 v) { return default(Vector3); }
        public static Vector4 operator *(Vector4 a, float b) { return a; }
        public override bool Equals(object o) { return false; }
        public override int GetHashCode() { return 0; }
    }
    public struct Quaternion
    {
        public float x, y, z, w;
        public Quaternion(float x, float y, float z, float w) : this() { this.x = x; this.y = y; this.z = z; this.w = w; }
        public static Quaternion identity;
        public Vector3 eulerAngles { get; set; }
        public Quaternion normalized { get { return this; } }
        public static Quaternion Euler(float x, float y, float z) { return identity; }
        public static Quaternion Euler(Vector3 v) { return identity; }
        public static Quaternion AngleAxis(float a, Vector3 v) { return identity; }
        public static Quaternion LookRotation(Vector3 f) { return identity; }
        public static Quaternion LookRotation(Vector3 f, Vector3 u) { return identity; }
        public static Quaternion FromToRotation(Vector3 a, Vector3 b) { return identity; }
        public static Quaternion Lerp(Quaternion a, Quaternion b, float t) { return a; }
        public static Quaternion Slerp(Quaternion a, Quaternion b, float t) { return a; }
        public static Quaternion RotateTowards(Quaternion a, Quaternion b, float t) { return a; }
        public static Quaternion Inverse(Quaternion a) { return a; }
        public static float Angle(Quaternion a, Quaternion b) { return 0; }
        public static float Dot(Quaternion a, Quaternion b) { return 0; }
        public void ToAngleAxis(out float a, out Vector3 ax) { a = 0; ax = default(Vector3); }
        public static Quaternion operator *(Quaternion a, Quaternion b) { return a; }
        public static Vector3 operator *(Quaternion a, Vector3 b) { return b; }
        public static bool operator ==(Quaternion a, Quaternion b) { return true; }
        public static bool operator !=(Quaternion a, Quaternion b) { return false; }
        public override bool Equals(object o) { return false; }
        public override int GetHashCode() { return 0; }
    }
    public struct Matrix4x4
    {
        public float m11, m13;
        public static Matrix4x4 Translate(Vector3 v) { return default(Matrix4x4); }
        public static Matrix4x4 Scale(Vector3 v) { return default(Matrix4x4); }
        public static Matrix4x4 identity;
        public static Matrix4x4 TRS(Vector3 p, Quaternion r, Vector3 s) { return identity; }
        public Vector3 MultiplyPoint(Vector3 p) { return p; }
        public Vector3 MultiplyPoint3x4(Vector3 p) { return p; }
        public Vector3 MultiplyVector(Vector3 p) { return p; }
        public Matrix4x4 inverse { get { return this; } }
        public static Matrix4x4 operator *(Matrix4x4 a, Matrix4x4 b) { return a; }
        public Vector3 lossyScale { get { return Vector3.one; } }
        public Quaternion rotation { get { return Quaternion.identity; } }
        public Vector4 GetColumn(int i) { return new Vector4(); }
    }
    public struct Color
    {
        public float r, g, b, a;
        public Color(float r, float g, float b) { this.r = r; this.g = g; this.b = b; this.a = 1; }
        public Color(float r, float g, float b, float a) { this.r = r; this.g = g; this.b = b; this.a = a; }
        public static Color white, black, red, green, blue, yellow, cyan, magenta, gray, grey, clear;
        public float grayscale { get { return 0; } }
        public float maxColorComponent { get { return 0; } }
        public Color linear { get { return this; } }
        public Color gamma { get { return this; } }
        public static Color Lerp(Color a, Color b, float t) { return a; }
        public static Color LerpUnclamped(Color a, Color b, float t) { return a; }
        public static Color HSVToRGB(float h, float s, float v) { return white; }
        public static Color HSVToRGB(float h, float s, float v, bool hdr) { return white; }
        public static void RGBToHSV(Color c, out float h, out float s, out float v) { h = s = v = 0; }
        public static Color operator *(Color a, float b) { return a; }
        public static Color operator *(float b, Color a) { return a; }
        public static Color operator *(Color a, Color b) { return a; }
        public static Color operator +(Color a, Color b) { return a; }
        public static Color operator -(Color a, Color b) { return a; }
        public static Color operator /(Color a, float b) { return a; }
        public static bool operator ==(Color a, Color b) { return true; }
        public static bool operator !=(Color a, Color b) { return false; }
        public static implicit operator Color(Color32 c) { return white; }
        public static implicit operator Vector4(Color c) { return default(Vector4); }
        public override bool Equals(object o) { return false; }
        public override int GetHashCode() { return 0; }
    }
    public struct Color32
    {
        public byte r, g, b, a;
        public Color32(byte r, byte g, byte b, byte a) { this.r = r; this.g = g; this.b = b; this.a = a; }
        public static implicit operator Color32(Color c) { return default(Color32); }
        public static Color32 Lerp(Color32 a, Color32 b, float t) { return a; }
    }
    public static class ColorUtility
    {
        public static bool TryParseHtmlString(string s, out Color c) { c = Color.white; return true; }
        public static string ToHtmlStringRGB(Color c) { return ""; }
        public static string ToHtmlStringRGBA(Color c) { return ""; }
    }
    public struct Rect
    {
        public float x, y, width, height;
        public Rect(float x, float y, float w, float h) : this() { this.x = x; this.y = y; width = w; height = h; }
        public Vector2 center { get; set; }
        public Vector2 size { get; set; }
        public Vector2 min { get; set; }
        public Vector2 max { get; set; }
        public float xMin { get; set; }
        public float yMin { get; set; }
        public float xMax { get; set; }
        public float yMax { get; set; }
        public bool Contains(Vector2 p) { return false; }
    }
    public struct Bounds
    { public float SqrDistance(Vector3 p) { return 0f; }
        public Bounds(Vector3 c, Vector3 s) : this() { center = c; size = s; extents = s; min = c; max = c; }
        public Vector3 center { get; set; }
        public Vector3 size { get; set; }
        public Vector3 extents { get; set; }
        public Vector3 min { get; set; }
        public Vector3 max { get; set; }
        public void Encapsulate(Vector3 p) { }
        public void Encapsulate(Bounds b) { }
        public void Expand(float a) { }
        public bool Contains(Vector3 p) { return false; }
        public bool Intersects(Bounds b) { return false; }
        public Vector3 ClosestPoint(Vector3 p) { return p; }
    }
    public struct Ray { public Ray(Vector3 o, Vector3 d) { origin = o; direction = d; } public Vector3 origin, direction; public Vector3 GetPoint(float d) { return origin; } }
    public struct RaycastHit
    {
        public Vector3 point { get { return default(Vector3); } }
        public Vector3 normal { get { return default(Vector3); } }
        public float distance { get { return 0; } }
        public Collider collider { get { return null; } }
        public Transform transform { get { return null; } }
        public Rigidbody rigidbody { get { return null; } }
    }
    public struct LayerMask
    {
        public int value { get; set; }
        public static implicit operator int(LayerMask m) { return 0; }
        public static implicit operator LayerMask(int m) { return default(LayerMask); }
        public static int GetMask(params string[] n) { return 0; }
        public static int NameToLayer(string n) { return 0; }
        public static string LayerToName(int n) { return ""; }
    }
    public enum QueryTriggerInteraction { UseGlobal, Ignore, Collide }
    public enum ForceMode { Force, Acceleration, Impulse, VelocityChange }
    public enum CollisionDetectionMode { Discrete, Continuous, ContinuousDynamic, ContinuousSpeculative }
    public enum RigidbodyInterpolation { None, Interpolate, Extrapolate }
    [Flags] public enum RigidbodyConstraints { None = 0, FreezePositionX = 2, FreezePositionY = 4, FreezePositionZ = 8, FreezeRotationX = 16, FreezeRotationY = 32, FreezeRotationZ = 64, FreezePosition = 14, FreezeRotation = 112, FreezeAll = 126 }

    public static class SystemInfo { public static bool supports2DArrayTextures { get { return true; } } public static string processorType { get { return ""; } } public static string graphicsDeviceName { get { return ""; } } }
    public static class Physics
    { public static int OverlapCapsuleNonAlloc(Vector3 a, Vector3 b, float r, Collider[] c, int m, QueryTriggerInteraction q) { return 0; }
      public static int BoxCastNonAlloc(Vector3 center, Vector3 halfExtents, Vector3 direction, RaycastHit[] results, Quaternion orientation, float maxDistance, int layerMask, QueryTriggerInteraction queryTriggerInteraction) { return 0; }
        public static bool CheckBox(Vector3 center, Vector3 halfExtents, Quaternion orientation, int layerMask, QueryTriggerInteraction q) { return false; }
        public static Vector3 gravity { get; set; }
        public static bool reuseCollisionCallbacks { get; set; }
        public const int DefaultRaycastLayers = -5;
        public const int AllLayers = -1;
        public const int IgnoreRaycastLayer = 4;
        public static int RaycastNonAlloc(Vector3 origin, Vector3 direction, RaycastHit[] results, float maxDistance, int layerMask, QueryTriggerInteraction q) { return 0; }
        public static bool Raycast(Vector3 o, Vector3 d) { return false; }
        public static bool Raycast(Vector3 o, Vector3 d, float m) { return false; }
        public static bool Raycast(Vector3 o, Vector3 d, float m, int l) { return false; }
        public static bool Raycast(Vector3 o, Vector3 d, float m, int l, QueryTriggerInteraction q) { return false; }
        public static bool Raycast(Vector3 o, Vector3 d, out RaycastHit h) { h = default(RaycastHit); return false; }
        public static bool Raycast(Vector3 o, Vector3 d, out RaycastHit h, float m) { h = default(RaycastHit); return false; }
        public static bool Raycast(Vector3 o, Vector3 d, out RaycastHit h, float m, int l) { h = default(RaycastHit); return false; }
        public static bool Raycast(Vector3 o, Vector3 d, out RaycastHit h, float m, int l, QueryTriggerInteraction q) { h = default(RaycastHit); return false; }
        public static bool Raycast(Ray r, out RaycastHit h, float m) { h = default(RaycastHit); return false; }
        public static bool Raycast(Ray r, out RaycastHit h, float m, int l) { h = default(RaycastHit); return false; }
        public static RaycastHit[] RaycastAll(Vector3 o, Vector3 d, float m) { return null; }
        public static RaycastHit[] RaycastAll(Vector3 o, Vector3 d, float m, int l, QueryTriggerInteraction q) { return null; }
        public static bool SphereCast(Vector3 o, float r, Vector3 d, out RaycastHit h, float m) { h = default(RaycastHit); return false; }
        public static bool SphereCast(Vector3 o, float r, Vector3 d, out RaycastHit h, float m, int l) { h = default(RaycastHit); return false; }
        public static bool SphereCast(Vector3 o, float r, Vector3 d, out RaycastHit h, float m, int l, QueryTriggerInteraction q) { h = default(RaycastHit); return false; }
        public static int SphereCastNonAlloc(Vector3 o, float r, Vector3 d, RaycastHit[] res, float m, int l, QueryTriggerInteraction q) { return 0; }
        public static Collider[] OverlapSphere(Vector3 p, float r) { return null; }
        public static Collider[] OverlapSphere(Vector3 p, float r, int l) { return null; }
        public static Collider[] OverlapSphere(Vector3 p, float r, int l, QueryTriggerInteraction q) { return null; }
        public static bool CheckSphere(Vector3 p, float r) { return false; }
        public static bool CheckSphere(Vector3 p, float r, int l, QueryTriggerInteraction q) { return false; }
        public static void IgnoreCollision(Collider a, Collider b) { }
        public static void IgnoreCollision(Collider a, Collider b, bool i) { }
        public static void IgnoreLayerCollision(int a, int b, bool i) { }
        public static void SyncTransforms() { }
    }

    public class Rigidbody : Component
    {
        public Vector3 linearVelocity { get; set; }   // Unity 6 (era velocity)
        public Vector3 angularVelocity { get; set; }
        public Vector3 position { get; set; }
        public Quaternion rotation { get; set; }
        public Vector3 centerOfMass { get; set; }
        public float mass { get; set; }
        public float linearDamping { get; set; }    // Unity 6 (era drag)
        public float angularDamping { get; set; }   // Unity 6 (era angularDrag)
        public float maxAngularVelocity { get; set; }
        public bool useGravity { get; set; }
        public bool isKinematic { get; set; }
        public bool detectCollisions { get; set; }
        public RigidbodyInterpolation interpolation { get; set; }
        public CollisionDetectionMode collisionDetectionMode { get; set; }
        public RigidbodyConstraints constraints { get; set; }
        public void AddForce(Vector3 f) { }
        public void AddForce(Vector3 f, ForceMode m) { }
        public void AddTorque(Vector3 f) { }
        public void AddTorque(Vector3 f, ForceMode m) { }
        public void AddRelativeForce(Vector3 f, ForceMode m) { }
        public void AddForceAtPosition(Vector3 f, Vector3 p) { }
        public void AddForceAtPosition(Vector3 f, Vector3 p, ForceMode m) { }
        public void MovePosition(Vector3 p) { }
        public void MoveRotation(Quaternion r) { }
        public void Sleep() { }
        public void WakeUp() { }
        public Vector3 GetPointVelocity(Vector3 p) { return p; }
    }
    public class Collider : Component
    {
        public bool enabled { get; set; }
        public bool isTrigger { get; set; }
        public Bounds bounds { get { return default(Bounds); } }
        public Rigidbody attachedRigidbody { get { return null; } }
        public PhysicsMaterial sharedMaterial { get; set; }
        public PhysicsMaterial material { get; set; }
        public Vector3 ClosestPoint(Vector3 p) { return p; }
        public bool Raycast(Ray r, out RaycastHit h, float m) { h = default(RaycastHit); return false; }
    }
    public class Joint : Component { public Rigidbody connectedBody { get; set; } public float breakForce { get; set; } }
    public class FixedJoint : Joint { }
    public class HingeJoint : Joint { }
    public class ConfigurableJoint : Joint { }
    public class SpringJoint : Joint { }
    public class PhysicsMaterial : Object { public PhysicsMaterial() { } public PhysicsMaterial(string n) { } public float dynamicFriction, staticFriction, bounciness; public PhysicsMaterialCombine frictionCombine, bounceCombine; }
    public enum PhysicsMaterialCombine { Average, Minimum, Multiply, Maximum }
    [System.Flags] public enum CollisionFlags { None = 0, Sides = 1, Above = 2, Below = 4 }
    public class CharacterController : Collider
    {
        public CollisionFlags Move(Vector3 motion) { return CollisionFlags.None; }
        public bool SimpleMove(Vector3 speed) { return false; }
        public bool isGrounded { get { return false; } }
        public Vector3 velocity { get { return default(Vector3); } }
        public float height { get; set; }
        public float radius { get; set; }
        public Vector3 center { get; set; }
        public float slopeLimit { get; set; }
        public float stepOffset { get; set; }
        public float skinWidth { get; set; }
        public float minMoveDistance { get; set; }
    }
    public class BoxCollider : Collider { public Vector3 center { get; set; } public Vector3 size { get; set; } }
    public class SphereCollider : Collider { public Vector3 center { get; set; } public float radius { get; set; } }
    public class CapsuleCollider : Collider { public Vector3 center { get; set; } public float radius { get; set; } public float height { get; set; } public int direction { get; set; } }
    public class MeshCollider : Collider { public Mesh sharedMesh { get; set; } public bool convex { get; set; } }
    public struct WheelHit { public Vector3 point, normal, forwardDir, sidewaysDir; public float force, forwardSlip, sidewaysSlip; public Collider collider; }
    public struct JointSpring { public float spring, damper, targetPosition; }
    public struct WheelFrictionCurve { public float extremumSlip, extremumValue, asymptoteSlip, asymptoteValue, stiffness; }
    public class WheelCollider : Collider
    {
        public float radius { get; set; }
        public float suspensionDistance { get; set; }
        public JointSpring suspensionSpring { get; set; }
        public Vector3 center { get; set; }
        public bool isGrounded { get { return false; } }
        public float rpm { get { return 0; } }
        public float motorTorque { get; set; }
        public float brakeTorque { get; set; }
        public float steerAngle { get; set; }
        public float mass { get; set; }
        public float forceAppPointDistance { get; set; }
        public WheelFrictionCurve forwardFriction { get; set; }
        public WheelFrictionCurve sidewaysFriction { get; set; }
        public bool GetGroundHit(out WheelHit h) { h = default(WheelHit); return false; }
        public void GetWorldPose(out Vector3 p, out Quaternion q) { p = default(Vector3); q = Quaternion.identity; }
        public void ConfigureVehicleSubsteps(float a, int b, int c) { }
    }
    public class Collision
    {
        public Collider collider { get { return null; } }
        public GameObject gameObject { get { return null; } }
        public Transform transform { get { return null; } }
        public Rigidbody rigidbody { get { return null; } }
        public Vector3 relativeVelocity { get { return default(Vector3); } }
        public ContactPoint[] contacts { get { return null; } }
        public int contactCount { get { return 0; } }
        public ContactPoint GetContact(int i) { return default(ContactPoint); }
    }
    public struct ContactPoint { public Vector3 point { get { return default(Vector3); } } public Vector3 normal { get { return default(Vector3); } } public Collider otherCollider { get { return null; } } }

    public static class Mathf
    {
        public const float PI = 3.14159f, Deg2Rad = 0.01745f, Rad2Deg = 57.29f, Infinity = float.PositiveInfinity, NegativeInfinity = float.NegativeInfinity, Epsilon = 1e-45f;
        public static float Abs(float f) { return f; }
        public static int Abs(int f) { return f; }
        public static float Sin(float f) { return f; }
        public static float Cos(float f) { return f; }
        public static float Tan(float f) { return f; }
        public static float Asin(float f) { return f; }
        public static float Acos(float f) { return f; }
        public static float Atan(float f) { return f; }
        public static float Atan2(float a, float b) { return a; }
        public static float Sqrt(float f) { return f; }
        public static float Pow(float a, float b) { return a; }
        public static float Exp(float a) { return a; }
        public static float Log(float a) { return a; }
        public static float Log(float a, float b) { return a; }
        public static float Log10(float a) { return a; }
        public static float Min(float a, float b) { return a; }
        public static float Min(params float[] a) { return 0; }
        public static int Min(int a, int b) { return a; }
        public static int Min(params int[] a) { return 0; }
        public static float Max(float a, float b) { return a; }
        public static float Max(params float[] a) { return 0; }
        public static int Max(int a, int b) { return a; }
        public static int Max(params int[] a) { return 0; }
        public static float Clamp(float v, float a, float b) { return v; }
        public static int Clamp(int v, int a, int b) { return v; }
        public static float Clamp01(float v) { return v; }
        public static float Lerp(float a, float b, float t) { return a; }
        public static float LerpUnclamped(float a, float b, float t) { return a; }
        public static float LerpAngle(float a, float b, float t) { return a; }
        public static float InverseLerp(float a, float b, float t) { return a; }
        public static float MoveTowards(float a, float b, float t) { return a; }
        public static float MoveTowardsAngle(float a, float b, float t) { return a; }
        public static float SmoothStep(float a, float b, float t) { return a; }
        public static float SmoothDamp(float a, float b, ref float v, float t) { return a; }
        public static float SmoothDamp(float a, float b, ref float v, float t, float m) { return a; }
        public static float SmoothDampAngle(float a, float b, ref float v, float t) { return a; }
        public static float DeltaAngle(float a, float b) { return a; }
        public static float Repeat(float a, float b) { return a; }
        public static float PingPong(float a, float b) { return a; }
        public static float Sign(float a) { return a; }
        public static float Round(float a) { return a; }
        public static int RoundToInt(float a) { return 0; }
        public static float Floor(float a) { return a; }
        public static int FloorToInt(float a) { return 0; }
        public static float Ceil(float a) { return a; }
        public static int CeilToInt(float a) { return 0; }
        public static bool Approximately(float a, float b) { return false; }
        public static float PerlinNoise(float a, float b) { return a; }
        public static bool IsPowerOfTwo(int v) { return false; }
        public static int NextPowerOfTwo(int v) { return v; }
    }
    public static class Random
    {
        public static float value { get { return 0; } }
        public static Vector3 insideUnitSphere { get { return default(Vector3); } }
        public static Vector2 insideUnitCircle { get { return default(Vector2); } }
        public static Vector3 onUnitSphere { get { return default(Vector3); } }
        public static Quaternion rotation { get { return Quaternion.identity; } }
        public static float Range(float a, float b) { return a; }
        public static int Range(int a, int b) { return a; }
        public static void InitState(int s) { }
        public static State state { get; set; }
        public struct State { }
        public static Color ColorHSV() { return Color.white; }
    }
    public static class Time
    { public static int captureFramerate;
        public static float time, deltaTime, fixedDeltaTime, unscaledTime, unscaledDeltaTime, timeScale, timeSinceLevelLoad, realtimeSinceStartup, smoothDeltaTime, fixedTime, maximumDeltaTime;
        public static double realtimeSinceStartupAsDouble, timeAsDouble;   // V2.2
        public static int frameCount;
    }
    public static class Input
    {
        public static bool GetKey(KeyCode k) { return false; }
        public static bool GetKeyDown(KeyCode k) { return false; }
        public static bool GetKeyUp(KeyCode k) { return false; }
        public static bool GetKey(string k) { return false; }
        public static bool GetKeyDown(string k) { return false; }
        public static bool GetButton(string b) { return false; }
        public static bool GetButtonDown(string b) { return false; }
        public static bool GetButtonUp(string b) { return false; }
        public static float GetAxis(string a) { return 0; }
        public static float GetAxisRaw(string a) { return 0; }
        public static bool GetMouseButton(int b) { return false; }
        public static bool GetMouseButtonDown(int b) { return false; }
        public static bool GetMouseButtonUp(int b) { return false; }
        public static Vector3 mousePosition { get { return default(Vector3); } }
        public static Vector2 mouseScrollDelta { get { return default(Vector2); } }
        public static bool anyKey { get { return false; } }
        public static bool anyKeyDown { get { return false; } }
        public static string inputString { get { return ""; } }
        public static string[] GetJoystickNames() { return null; }
    }
    public enum KeyCode
    {
        None, Backspace, Delete, Tab, Clear, Return, Pause, Escape, Space, Keypad0, Keypad1, Keypad2, Keypad3, Keypad4, Keypad5, Keypad6, Keypad7, Keypad8, Keypad9, KeypadPeriod, KeypadDivide, KeypadMultiply, KeypadMinus, KeypadPlus, KeypadEnter, KeypadEquals,
        UpArrow, DownArrow, RightArrow, LeftArrow, Insert, Home, End, PageUp, PageDown, F1, F2, F3, F4, F5, F6, F7, F8, F9, F10, F11, F12,
        Alpha0, Alpha1, Alpha2, Alpha3, Alpha4, Alpha5, Alpha6, Alpha7, Alpha8, Alpha9, Exclaim, Quote, Hash, Dollar, Ampersand, Comma, Minus, Period, Slash, Colon, Semicolon, Less, Equals, Greater, Question, At, LeftBracket, Backslash, RightBracket, Underscore, BackQuote,
        A, B, C, D, E, F, G, H, I, J, K, L, M, N, O, P, Q, R, S, T, U, V, W, X, Y, Z,
        Numlock, CapsLock, ScrollLock, RightShift, LeftShift, RightControl, LeftControl, RightAlt, LeftAlt, LeftCommand, RightCommand, LeftWindows, RightWindows, AltGr, Help, Print, SysReq, Break, Menu,
        Mouse0, Mouse1, Mouse2, JoystickButton0, JoystickButton1, JoystickButton2, JoystickButton3, JoystickButton4, JoystickButton5, JoystickButton6, JoystickButton7, JoystickButton8, JoystickButton9, Joystick1Button0, Joystick1Button1, Joystick1Button2, Joystick1Button3, Joystick1Button4, Joystick1Button5, Joystick1Button6, Joystick1Button7, Joystick1Button8, Joystick1Button9, Joystick2Button0, Joystick2Button1, Joystick2Button2, Joystick2Button3, Joystick2Button4, Joystick2Button5, Joystick2Button6, Joystick2Button7, Joystick2Button8, Joystick2Button9,
    }
    public static class PlayerPrefs
    {
        public static int GetInt(string k) { return 0; }
        public static int GetInt(string k, int d) { return d; }
        public static float GetFloat(string k) { return 0; }
        public static float GetFloat(string k, float d) { return d; }
        public static string GetString(string k) { return ""; }
        public static string GetString(string k, string d) { return d; }
        public static void SetInt(string k, int v) { }
        public static void SetFloat(string k, float v) { }
        public static void SetString(string k, string v) { }
        public static bool HasKey(string k) { return false; }
        public static void DeleteKey(string k) { }
        public static void DeleteAll() { }
        public static void Save() { }
    }
    public static class Resources
    { public static T[] FindObjectsOfTypeAll<T>() where T : Object { return new T[0]; }
        public static T Load<T>(string p) where T : Object { return null; }
        public static Object Load(string p) { return null; }
        public static T[] LoadAll<T>(string p) where T : Object { return null; }
        public static T GetBuiltinResource<T>(string p) where T : Object { return null; }
        public static AsyncOperation UnloadUnusedAssets() { return null; }
    }
    public static class Debug
    {
        public static void Log(object o) { }
        public static void Log(object o, Object c) { }
        public static void LogWarning(object o) { }
        public static void LogWarning(object o, Object c) { }
        public static void LogError(object o) { }
        public static void LogError(object o, Object c) { }
        public static void LogException(Exception e) { }
        public static void DrawLine(Vector3 a, Vector3 b) { }
        public static void DrawLine(Vector3 a, Vector3 b, Color c) { }
        public static void DrawLine(Vector3 a, Vector3 b, Color c, float d) { }
        public static void DrawRay(Vector3 a, Vector3 b) { }
        public static void DrawRay(Vector3 a, Vector3 b, Color c) { }
        public static void Assert(bool b) { }
        public static void Assert(bool b, string m) { }
    }
    public static class Gizmos
    {
        public static Color color { get; set; }
        public static Matrix4x4 matrix { get; set; }
        public static void DrawLine(Vector3 a, Vector3 b) { }
        public static void DrawSphere(Vector3 a, float r) { }
        public static void DrawWireSphere(Vector3 a, float r) { }
        public static void DrawCube(Vector3 a, Vector3 s) { }
        public static void DrawWireCube(Vector3 a, Vector3 s) { }
        public static void DrawRay(Vector3 a, Vector3 b) { }
    }
    public enum LogType { Error, Assert, Warning, Log, Exception }
    public static class Application
    {
        public static bool isPlaying { get { return true; } }
        public static event System.Action quitting;
        public delegate void LogCallback(string c, string s, LogType t);
        public static event LogCallback logMessageReceived;
        public static string companyName { get { return ""; } }
        public static string productName { get { return ""; } }
        public static bool isEditor { get { return false; } }
        public static bool isBatchMode { get { return false; } }
        public static bool isFocused { get { return true; } }
        public static string persistentDataPath { get { return ""; } }
        public static string dataPath { get { return ""; } }
        public static string version { get { return ""; } }
        public static int targetFrameRate { get; set; }
        public static bool runInBackground { get; set; }
        public static RuntimePlatform platform { get { return 0; } }
        public static void Quit() { }
        public static bool CanStreamedLevelBeLoaded(string s) { return true; }
        public static bool CanStreamedLevelBeLoaded(int s) { return true; }
        public static void OpenURL(string u) { }
    }
    public enum RuntimePlatform { WindowsPlayer, OSXPlayer, LinuxPlayer, WebGLPlayer, Android, IPhonePlayer, WindowsEditor, OSXEditor }
    public static class Screen
    {
        public static int width { get { return 0; } }
        public static int height { get { return 0; } }
        public static bool fullScreen { get; set; }
        public static FullScreenMode fullScreenMode { get; set; }
        public static float dpi { get { return 0; } }
        public static void SetResolution(int w, int h, bool f) { } public static void SetResolution(int w, int h, FullScreenMode m) { }
        public static Resolution currentResolution { get { return default(Resolution); } }
        public static Resolution[] resolutions { get { return null; } }
    }
    public struct Resolution { public int width, height; public int refreshRate; }
    public enum FullScreenMode { ExclusiveFullScreen, FullScreenWindow, MaximizedWindow, Windowed }
    public static class Cursor
    {
        public static CursorLockMode lockState { get; set; }
        public static bool visible { get; set; }
    }
    public enum CursorLockMode { None, Locked, Confined }
    public static class QualitySettings
    {
        public static string[] names { get { return null; } }
        public static int GetQualityLevel() { return 0; }
        public static void SetQualityLevel(int i) { }
        public static void SetQualityLevel(int i, bool b) { }
        public static int vSyncCount { get; set; }
        public static ShadowQuality shadows { get; set; }
        public static float shadowDistance { get; set; }
        public static int antiAliasing { get; set; }
        public static float lodBias { get; set; }
    }
    public enum ShadowQuality { Disable, HardOnly, All }
    public static class RenderSettings
    {
        public static Rendering.AmbientMode ambientMode { get; set; }
        public static Color ambientLight { get; set; }
        public static Color ambientSkyColor { get; set; }
        public static Color ambientEquatorColor { get; set; }
        public static Color ambientGroundColor { get; set; }
        public static float ambientIntensity { get; set; }
        public static bool fog { get; set; }
        public static Color fogColor { get; set; }
        public static FogMode fogMode { get; set; }
        public static float fogDensity { get; set; }
        public static float fogStartDistance { get; set; }
        public static float fogEndDistance { get; set; }
        public static Material skybox { get; set; }
        public static Light sun { get; set; }
        public static Rendering.DefaultReflectionMode defaultReflectionMode { get; set; }
        public static float reflectionIntensity { get; set; }
    }
    public enum FogMode { Linear = 1, Exponential, ExponentialSquared }
    public static class AudioListenerStatic { }
    public class AudioListener : Behaviour
    {
        public static float volume { get; set; }
        public static bool pause { get; set; }
    }
    public enum AudioDataLoadState { Unloaded, Loading, Loaded, Failed }
    public class AudioClip : Object
    {
        public bool LoadAudioData() { return true; }
        public AudioDataLoadState loadState { get { return AudioDataLoadState.Loaded; } }
        public float length { get { return 0; } }
        public int samples { get { return 0; } }
        public int channels { get { return 0; } }
        public int frequency { get { return 0; } }
        public static AudioClip Create(string n, int l, int c, int f, bool s) { return null; }
        public bool SetData(float[] d, int o) { return true; }
        public bool GetData(float[] d, int o) { return true; }
    }
    public class AudioSource : Behaviour
    {
        public AudioClip clip { get; set; }
        public float volume { get; set; }
        public float pitch { get; set; }
        public bool loop { get; set; }
        public bool playOnAwake { get; set; }
        public bool isPlaying { get { return false; } }
        public float spatialBlend { get; set; }
        public float time { get; set; }
        public float minDistance { get; set; }
        public float maxDistance { get; set; }
        public bool ignoreListenerPause { get; set; }
        public bool ignoreListenerVolume { get; set; }
        public bool mute { get; set; }
        public float dopplerLevel { get; set; }
        public float panStereo { get; set; }
        public int priority { get; set; }
        public AudioRolloffMode rolloffMode { get; set; }
        public Audio.AudioMixerGroup outputAudioMixerGroup { get; set; }
        public void Play() { }
        public void PlayDelayed(float d) { }
        public void Stop() { }
        public void Pause() { }
        public void UnPause() { }
        public void PlayOneShot(AudioClip c) { }
        public void PlayOneShot(AudioClip c, float v) { }
        public static void PlayClipAtPoint(AudioClip c, Vector3 p) { }
        public static void PlayClipAtPoint(AudioClip c, Vector3 p, float v) { }
    }
    public enum AudioRolloffMode { Logarithmic, Linear, Custom }

    public class Shader : Object
    {
        public static Shader Find(string n) { return null; }
        public bool isSupported { get { return true; } }
        public static int PropertyToID(string n) { return 0; }
        public static void SetGlobalColor(string n, Color c) { }
        public static void SetGlobalFloat(string n, float f) { }
        public static void SetGlobalVector(string n, Vector4 v) { }
        public static void SetGlobalTexture(string n, Texture t) { }
    }
    public class Material : Object
    {
        public Material(Shader s) { }
        public Material(Material m) { }
        public Vector2 GetTextureScale(string n) { return default; }
        public Shader shader { get; set; }
        public Color color { get; set; }
        public Texture mainTexture { get; set; }
        public Vector2 mainTextureScale { get; set; }
        public Vector2 mainTextureOffset { get; set; }
        public int renderQueue { get; set; }
        public bool enableInstancing { get; set; }
        public MaterialGlobalIlluminationFlags globalIlluminationFlags { get; set; }
        public bool HasProperty(string n) { return false; }
        public bool HasProperty(int n) { return false; }
        public void SetColor(string n, Color c) { }
        public void SetColor(int n, Color c) { }
        public Color GetColor(string n) { return Color.white; }
        public Color GetColor(int n) { return Color.white; }
        public void SetFloat(string n, float f) { }
        public void SetFloat(int n, float f) { }
        public float GetFloat(string n) { return 0; }
        public float GetFloat(int n) { return 0; }
        public void SetInt(string n, int f) { }
        public int GetInt(string n) { return 0; }
        public void SetTexture(string n, Texture t) { }
        public void SetTexture(int n, Texture t) { }
        public Texture GetTexture(string n) { return null; }
        public Texture GetTexture(int n) { return null; }
        public void SetVector(string n, Vector4 v) { }
        public Vector4 GetVector(string n) { return default(Vector4); }
        public void SetTextureScale(string n, Vector2 v) { }
        public void SetTextureOffset(string n, Vector2 v) { }
        public void EnableKeyword(string k) { }
        public void DisableKeyword(string k) { }
        public bool IsKeywordEnabled(string k) { return false; }
        public void SetOverrideTag(string a, string b) { }
        public void SetShaderPassEnabled(string a, bool b) { }
        public void CopyPropertiesFromMaterial(Material m) { }
    }
    [Flags] public enum MaterialGlobalIlluminationFlags { None = 0, RealtimeEmissive = 1, BakedEmissive = 2, EmissiveIsBlack = 4, AnyEmissive = 3 }
    public class MaterialPropertyBlock
    {
        public void SetColor(string n, Color c) { }
        public void SetColor(int n, Color c) { }
        public void SetFloat(string n, float f) { }
        public void SetFloat(int n, float f) { }
        public void SetTexture(string n, Texture t) { }
        public void SetVector(string n, Vector4 v) { }
        public Color GetColor(string n) { return Color.white; }
        public void Clear() { }
        public bool isEmpty { get { return true; } }
    }
    public class Texture : Object
    {
        public int width { get; set; }
        public int height { get; set; }
        public FilterMode filterMode { get; set; }
        public TextureWrapMode wrapMode { get; set; }
        public int anisoLevel { get; set; }
    }
    public enum FilterMode { Point, Bilinear, Trilinear }
    public enum TextureWrapMode { Repeat, Clamp, Mirror, MirrorOnce }
    public enum TextureFormat { Alpha8 = 1, RGB24 = 3, RGBA32 = 4, ARGB32 = 5, RGBAFloat = 20, R8 = 63 }
    public class Texture2D : Texture
    {
        public Texture2D(int w, int h) { }
        public Texture2D(int w, int h, TextureFormat f, bool m) { }
        public Texture2D(int w, int h, TextureFormat f, bool m, bool l) { }
        public static Texture2D whiteTexture { get { return null; } }
        public static Texture2D blackTexture { get { return null; } }
        public void SetPixel(int x, int y, Color c) { }
        public void SetPixels(Color[] c) { }
        public void SetPixels32(Color32[] c) { }
        public Color GetPixel(int x, int y) { return Color.white; }
        public Color GetPixelBilinear(float x, float y) { return Color.white; }
        public Color[] GetPixels() { return null; }
        public Color32[] GetPixels32() { return null; }
        public void Apply() { }
        public void Apply(bool m) { }
        public void Apply(bool m, bool r) { }
        public bool LoadImage(byte[] d) { return true; }
        public byte[] EncodeToPNG() { return null; }
        public byte[] EncodeToJPG(int q) { return null; }
        public void ReadPixels(Rect r, int x, int y) { }
        public bool isReadable { get { return true; } }
    }
    public class Texture2DArray : Texture
    {
        public Texture2DArray(int w, int h, int n, TextureFormat f, bool m, bool l) { }
        public void SetPixels32(Color32[] c, int k) { }
        public void Apply(bool m, bool r) { }
    }
    public enum RenderTextureReadWrite { Default, Linear, sRGB }
    public static class Graphics { public static void Blit(Texture a, RenderTexture b) { } }
    public enum RenderTextureFormat { ARGB32, Depth, ARGBHalf, Default = 7, DefaultHDR = 9 }
    public class RenderTexture : Texture
    {
        public RenderTexture(int w, int h, int d) { }
        public RenderTexture(int w, int h, int d, RenderTextureFormat f) { }
        public int antiAliasing { get; set; }
        public bool useMipMap { get; set; }
        public bool autoGenerateMips { get; set; }
        public static RenderTexture active { get; set; }
        public bool Create() { return true; }
        public void Release() { }
        public bool IsCreated() { return true; }
        public static RenderTexture GetTemporary(int w, int h, int d) { return null; }
        public static RenderTexture GetTemporary(int w, int h, int d, RenderTextureFormat f, RenderTextureReadWrite rw) { return null; }
        public static void ReleaseTemporary(RenderTexture r) { }
    }
    public enum SpriteMeshType { FullRect, Tight }
    public class Sprite : Object
    {
        public Rect rect { get { return default(Rect); } }
        public Rect textureRect { get { return default(Rect); } }
        public Vector4 border { get { return default(Vector4); } }
        public Texture2D texture { get { return null; } }
        public Vector2 pivot { get { return default(Vector2); } }
        public float pixelsPerUnit { get { return 100; } }
        public Bounds bounds { get { return default(Bounds); } }
        public static Sprite Create(Texture2D t, Rect r, Vector2 p) { return null; }
        public static Sprite Create(Texture2D t, Rect r, Vector2 p, float ppu) { return null; }
        public static Sprite Create(Texture2D t, Rect r, Vector2 p, float ppu, uint e, SpriteMeshType m) { return null; }
        public static Sprite Create(Texture2D t, Rect r, Vector2 p, float ppu, uint e, SpriteMeshType m, Vector4 b) { return null; }
    }
    public class Font : Object
    {
        public Font() { }
        public Font(string n) { }
        public Material material { get; set; }
        public bool dynamic { get { return true; } }
        public int fontSize { get { return 0; } }
        public static Font CreateDynamicFontFromOSFont(string n, int s) { return null; }
        public void RequestCharactersInTexture(string s, int size) { }
        public void RequestCharactersInTexture(string s, int size, FontStyle st) { }
        public bool GetCharacterInfo(char c, out CharacterInfo info, int size) { info = default(CharacterInfo); return false; }
    }
    public struct CharacterInfo { public int advance; }
    public enum FontStyle { Normal, Bold, Italic, BoldAndItalic }
    public enum TextAnchor { UpperLeft, UpperCenter, UpperRight, MiddleLeft, MiddleCenter, MiddleRight, LowerLeft, LowerCenter, LowerRight }
    public enum TextAlignment { Left, Center, Right }
    public enum HorizontalWrapMode { Wrap, Overflow }
    public enum VerticalWrapMode { Truncate, Overflow }

    public class Mesh : Object
    {
        public Mesh() { }
        public BoneWeight[] boneWeights { get; set; }
        public Matrix4x4[] bindposes { get; set; }
        public bool isReadable { get { return true; } }
        public Vector3[] vertices { get; set; }
        public Vector3[] normals { get; set; }
        public Vector2[] uv { get; set; }
        public Vector2[] uv2 { get; set; }
        public Color[] colors { get; set; }
        public Color32[] colors32 { get; set; }
        public int[] triangles { get; set; }
        public Vector4[] tangents { get; set; }
        public Bounds bounds { get; set; }
        public int vertexCount { get { return 0; } }
        public int subMeshCount { get; set; }
        public Rendering.IndexFormat indexFormat { get; set; }
        public void SetVertices(List<Vector3> v) { }
        public void SetNormals(List<Vector3> v) { }
        public void SetUVs(int c, System.Collections.Generic.List<Vector4> l) { }
        public void SetUVs(int c, List<Vector2> v) { }
        public void SetColors(List<Color> v) { }
        public void SetTriangles(List<int> t, int s) { }
        public void SetTriangles(int[] t, int s) { }
        public int[] GetTriangles(int s) { return null; }
        public void RecalculateNormals() { }
        public void RecalculateBounds() { }
        public void RecalculateTangents() { }
        public void Clear() { }
        public void MarkDynamic() { }
        public void UploadMeshData(bool b) { }
        public void CombineMeshes(CombineInstance[] c) { }
        public void CombineMeshes(CombineInstance[] c, bool merge) { }
        public void CombineMeshes(CombineInstance[] c, bool merge, bool mat) { }
    }
    public struct CombineInstance { public Mesh mesh; public Matrix4x4 transform; public int subMeshIndex; }
    public class MeshFilter : Component { public Mesh sharedMesh { get; set; } public Mesh mesh { get; set; } }
    public class Renderer : Component
    {
        public bool enabled { get; set; } public bool forceRenderingOff { get; set; }
        public Material sharedMaterial { get; set; }
        public Material[] sharedMaterials { get; set; }
        public Material material { get; set; }
        public Material[] materials { get; set; }
        public Bounds bounds { get { return default(Bounds); } }
        public Bounds localBounds { get; set; }
        public bool isVisible { get { return true; } }
        public Rendering.ShadowCastingMode shadowCastingMode { get; set; }
        public bool receiveShadows { get; set; }
        public int sortingOrder { get; set; }
        public int sortingLayerID { get; set; }
        public string sortingLayerName { get; set; }
        public int lightmapIndex { get; set; }
        public bool allowOcclusionWhenDynamic { get; set; }
        public Rendering.LightProbeUsage lightProbeUsage { get; set; }
        public Rendering.ReflectionProbeUsage reflectionProbeUsage { get; set; }
        public MotionVectorGenerationMode motionVectorGenerationMode { get; set; }
        public void SetPropertyBlock(MaterialPropertyBlock b) { }
        public void SetPropertyBlock(MaterialPropertyBlock b, int i) { }
        public void GetPropertyBlock(MaterialPropertyBlock b) { }
        public bool HasPropertyBlock() { return false; }
    }
    public enum MotionVectorGenerationMode { Camera, Object, ForceNoMotion }
    public class MeshRenderer : Renderer { public ReceiveGI receiveGI { get; set; } }
    public enum ReceiveGI { Lightmaps = 1, LightProbes = 2 }
    public enum LightmapBakeType { Realtime = 4, Baked = 2, Mixed = 1 }
    public class LightingSettings : Object
    {
        public enum Lightmapper { Enlighten = 0, ProgressiveCPU = 1, ProgressiveGPU = 2 }
        public bool bakedGI { get; set; }
        public bool realtimeGI { get; set; }
        public Lightmapper lightmapper { get; set; }
        public float lightmapResolution { get; set; }
        public MixedLightingMode mixedBakeMode { get; set; }
    }
    public enum MixedLightingMode { IndirectOnly = 0, Shadowmask = 2, Subtractive = 1 }
    public struct BoneWeight { public int boneIndex0, boneIndex1, boneIndex2, boneIndex3; public float weight0, weight1, weight2, weight3; }
    public class SkinnedMeshRenderer : Renderer { public Bounds localBounds { get; set; } public bool updateWhenOffscreen { get; set; } public Mesh sharedMesh { get; set; } public Transform[] bones { get; set; } public Transform rootBone { get; set; } public void BakeMesh(Mesh m) { } public void BakeMesh(Mesh mesh, bool useScale) { } }
    public class SpriteRenderer : Renderer { public Sprite sprite { get; set; } public Color color { get; set; } public bool flipX { get; set; } }
    public class TrailRenderer : Renderer
    {
        public float time { get; set; }
        public float startWidth { get; set; }
        public float endWidth { get; set; }
        public float widthMultiplier { get; set; }
        public Color startColor { get; set; }
        public Color endColor { get; set; }
        public Gradient colorGradient { get; set; }
        public AnimationCurve widthCurve { get; set; }
        public bool emitting { get; set; }
        public float minVertexDistance { get; set; }
        public int numCapVertices { get; set; }
        public int numCornerVertices { get; set; }
        public LineAlignment alignment { get; set; }
        public LineTextureMode textureMode { get; set; }
        public void Clear() { }
    }
    public enum LineAlignment { View, TransformZ }
    public enum LineTextureMode { Stretch, Tile, DistributePerSegment, RepeatPerSegment }
    public class LineRenderer : Renderer
    {
        public int positionCount { get; set; }
        public float startWidth { get; set; }
        public float endWidth { get; set; }
        public float widthMultiplier { get; set; }
        public Color startColor { get; set; }
        public Color endColor { get; set; }
        public Gradient colorGradient { get; set; }
        public AnimationCurve widthCurve { get; set; }
        public bool useWorldSpace { get; set; }
        public bool loop { get; set; }
        public int numCapVertices { get; set; }
        public int numCornerVertices { get; set; }
        public LineAlignment alignment { get; set; }
        public void SetPosition(int i, Vector3 p) { }
        public void SetPositions(Vector3[] p) { }
    }
    public class TextMesh : Component
    {
        public string text { get; set; }
        public Font font { get; set; }
        public int fontSize { get; set; }
        public FontStyle fontStyle { get; set; }
        public float characterSize { get; set; }
        public float lineSpacing { get; set; }
        public TextAnchor anchor { get; set; }
        public TextAlignment alignment { get; set; }
        public Color color { get; set; }
        public float offsetZ { get; set; }
        public bool richText { get; set; }
    }
    public class Gradient
    {
        public GradientColorKey[] colorKeys { get; set; }
        public GradientAlphaKey[] alphaKeys { get; set; }
        public GradientMode mode { get; set; }
        public void SetKeys(GradientColorKey[] c, GradientAlphaKey[] a) { }
        public Color Evaluate(float t) { return Color.white; }
    }
    public enum GradientMode { Blend, Fixed }
    public struct GradientColorKey { public Color color; public float time; public GradientColorKey(Color c, float t) { color = c; time = t; } }
    public struct GradientAlphaKey { public float alpha; public float time; public GradientAlphaKey(float a, float t) { alpha = a; time = t; } }
    public struct Keyframe { public Keyframe(float t, float v) { time = t; value = v; inTangent = outTangent = 0; } public Keyframe(float t, float v, float i, float o) { time = t; value = v; inTangent = i; outTangent = o; } public float time, value, inTangent, outTangent; }
    public class AnimationCurve
    {
        public AnimationCurve() { }
        public AnimationCurve(params Keyframe[] k) { }
        public Keyframe[] keys { get; set; }
        public float Evaluate(float t) { return 0; }
        public int AddKey(float t, float v) { return 0; }
        public static AnimationCurve Linear(float a, float b, float c, float d) { return null; }
        public static AnimationCurve EaseInOut(float a, float b, float c, float d) { return null; }
        public static AnimationCurve Constant(float a, float b, float c) { return null; }
    }
    public class Animator : Behaviour
    {
        public AnimatorCullingMode cullingMode { get; set; }
        public RuntimeAnimatorController runtimeAnimatorController { get; set; }
        public float speed { get; set; }
        public bool applyRootMotion { get; set; }
        public void SetTrigger(string s) { }
        public void SetBool(string s, bool b) { }
        public void SetFloat(string s, float f) { }
        public void SetInteger(string s, int i) { }
        public void Play(string s) { }
        public void Rebind() { }
        public void Update(float dt) { }
    }
    public class RuntimeAnimatorController : Object { }
    public enum AnimatorCullingMode { AlwaysAnimate, CullUpdateTransforms, CullCompletely }
    public class Animation : Behaviour { }

    public enum LightType { Spot, Directional, Point, Area }
    public enum LightShadows { None, Hard, Soft }
    public enum LightRenderMode { Auto, ForcePixel, ForceVertex }
    public class GUIUtility { public static string systemCopyBuffer { get; set; } }
    public static class ScreenCapture { public static void CaptureScreenshot(string f, int superSize = 1) { } public static Texture2D CaptureScreenshotAsTexture(int superSize = 1) { return null; } }
    public class Light : Behaviour
    {
        public LightmapBakeType lightmapBakeType { get; set; }
        public LightType type { get; set; }
        public Color color { get; set; }
        public float intensity { get; set; }
        public float range { get; set; }
        public float spotAngle { get; set; }
        public float innerSpotAngle { get; set; }
        public LightShadows shadows { get; set; }
        public float shadowStrength { get; set; }
        public float shadowNormalBias { get; set; }   // v0.9u
        public float bounceIntensity { get; set; }
        public LightRenderMode renderMode { get; set; }
        public int cullingMask { get; set; }
        public float colorTemperature { get; set; }
        public bool useColorTemperature { get; set; }
    }
    public enum CameraClearFlags { Skybox = 1, Color = 2, SolidColor = 2, Depth = 3, Nothing = 4 }
    public enum CameraType { Game = 1, SceneView = 2, Preview = 4, VR = 8, Reflection = 16 }
    public static class GL { public static bool invertCulling { get; set; } }
    public class Camera : Behaviour
    { public Matrix4x4 worldToCameraMatrix { get; set; } public Matrix4x4 CalculateObliqueMatrix(Vector4 p) { return default(Matrix4x4); } 
        public CameraType cameraType { get; set; }
        public Matrix4x4 projectionMatrix { get; set; }
        public void ResetProjectionMatrix() { }
        public static Camera main { get { return null; } }
        public static Camera current { get { return null; } }
        public static Camera[] allCameras { get { return null; } }
        public static int allCamerasCount { get { return 0; } }
        public static int GetAllCameras(Camera[] c) { return 0; }
        public float fieldOfView { get; set; }
        public float nearClipPlane { get; set; }
        public float farClipPlane { get; set; }
        public float depth { get; set; }
        public float aspect { get; set; }
        public bool orthographic { get; set; }
        public float orthographicSize { get; set; }
        public Rect rect { get; set; }
        public Rect pixelRect { get; set; }
        public int pixelWidth { get { return 0; } }
        public int pixelHeight { get { return 0; } }
        public CameraClearFlags clearFlags { get; set; }
        public Color backgroundColor { get; set; }
        public RenderTexture targetTexture { get; set; }
        public int cullingMask { get; set; }
        public bool allowHDR { get; set; }
        public bool allowMSAA { get; set; }
        public bool useOcclusionCulling { get; set; }
        public DepthTextureMode depthTextureMode { get; set; }
        public void Render() { }
        public void CopyFrom(Camera c) { }
        public void ResetAspect() { }
        public Vector3 WorldToScreenPoint(Vector3 p) { return p; }
        public Vector3 WorldToViewportPoint(Vector3 p) { return p; }
        public Vector3 ScreenToWorldPoint(Vector3 p) { return p; }
        public Vector3 ViewportToWorldPoint(Vector3 p) { return p; }
        public Ray ScreenPointToRay(Vector3 p) { return default(Ray); }
        public Ray ViewportPointToRay(Vector3 p) { return default(Ray); }
    }
    [Flags] public enum DepthTextureMode { None = 0, Depth = 1, DepthNormals = 2, MotionVectors = 4 }
    public class Skybox : Behaviour { public Material material { get; set; } }
    public class ReflectionProbe : Behaviour
    {
        public Rendering.ReflectionProbeMode mode { get; set; }
        public Rendering.ReflectionProbeRefreshMode refreshMode { get; set; }
        public Rendering.ReflectionProbeTimeSlicingMode timeSlicingMode { get; set; }
        public int resolution { get; set; }
        public Vector3 size { get; set; }
        public Vector3 center { get; set; }
        public bool boxProjection { get; set; }
        public float intensity { get; set; }
        public float farClipPlane { get; set; }
        public float nearClipPlane { get; set; }
        public int cullingMask { get; set; }
        public bool hdr { get; set; }
        public int importance { get; set; }
        public int RenderProbe() { return 0; }
        public bool IsFinishedRendering(int id) { return true; }
    }
    public struct LOD { public float screenRelativeTransitionHeight; public float fadeTransitionWidth; public Renderer[] renderers; public LOD(float h, Renderer[] r) { screenRelativeTransitionHeight = h; fadeTransitionWidth = 0; renderers = r; } }
    public class LODGroup : Component { public LOD[] GetLODs() { return null; } public void SetLODs(LOD[] l) { } public void RecalculateBounds() { } public int lodCount; }
    public class TerrainLayer : Object { public Texture2D diffuseTexture, normalMapTexture; public Vector2 tileSize, tileOffset; public float smoothness, metallic; public Vector4 diffuseRemapMin, diffuseRemapMax; }
    public class TerrainData : Object
    {
        public int heightmapResolution, alphamapResolution, baseMapResolution, detailResolution;
        public Vector3 size;
        public TerrainLayer[] terrainLayers; public Texture2D[] alphamapTextures;
        public void SetHeights(int x, int y, float[,] h) { }
        public float[,] GetHeights(int x, int y, int w, int h) { return new float[w, h]; }
        public void SetAlphamaps(int x, int y, float[,,] a) { }
        public float GetSteepness(float x, float y) { return 0f; }
        public float GetHeight(int x, int y) { return 0f; }
    }
    public class Terrain : Behaviour
    {
        public static Terrain activeTerrain;
        public TerrainData terrainData;
        public float heightmapPixelError, basemapDistance, treeDistance, detailObjectDistance;
        public Material materialTemplate;
        public bool drawInstanced;
        public UnityEngine.Rendering.ShadowCastingMode shadowCastingMode;
        public float SampleHeight(Vector3 p) { return 0f; }
        public static GameObject CreateTerrainGameObject(TerrainData d) { return new GameObject(); }
    }
    public class TerrainCollider : Collider { public TerrainData terrainData; }
    public class TextAsset : Object { public string text { get { return ""; } } public byte[] bytes { get { return new byte[0]; } } public TextAsset() { } public TextAsset(string t) { } }
    public static class JsonUtility
    {
        public static T FromJson<T>(string j) { return default(T); }
        public static string ToJson(object o) { return ""; }
        public static string ToJson(object o, bool bonito) { return ""; }
        public static void FromJsonOverwrite(string j, object o) { }
    }
    public struct Hash128
    {
        public static Hash128 Compute(string s) { return new Hash128(); }
        public override string ToString() { return ""; }
    }
    public static class DynamicGI { public static void UpdateEnvironment() { } }

    public class ParticleSystem : Component
    {
        public bool isPlaying { get { return false; } }
        public bool isEmitting { get { return false; } }
        public bool isStopped { get { return false; } }
        public int particleCount { get { return 0; } }
        public MainModule main { get { return default(MainModule); } }
        public EmissionModule emission { get { return default(EmissionModule); } }
        public ShapeModule shape { get { return default(ShapeModule); } }
        public ColorOverLifetimeModule colorOverLifetime { get { return default(ColorOverLifetimeModule); } }
        public SizeOverLifetimeModule sizeOverLifetime { get { return default(SizeOverLifetimeModule); } }
        public RotationOverLifetimeModule rotationOverLifetime { get { return default(RotationOverLifetimeModule); } }
        public VelocityOverLifetimeModule velocityOverLifetime { get { return default(VelocityOverLifetimeModule); } }
        public NoiseModule noise { get { return default(NoiseModule); } }
        public TrailModule trails { get { return default(TrailModule); } }
        public void Play() { }
        public void Play(bool c) { }
        public void Stop() { }
        public void Stop(bool c) { }
        public void Stop(bool c, ParticleSystemStopBehavior b) { }
        public void Pause() { }
        public void Clear() { }
        public void Emit(int n) { }
        public void Emit(EmitParams p, int n) { }
        public struct EmitParams { public Vector3 position { get; set; } public Vector3 velocity { get; set; } public Color32 startColor { get; set; } public float startSize { get; set; } public float startLifetime { get; set; } public bool applyShapeToPosition { get; set; } }
        public struct MinMaxCurve
        {
            public MinMaxCurve(float c) { constant = c; mode = 0; constantMin = constantMax = c; }
            public MinMaxCurve(float a, float b) { constant = 0; mode = 0; constantMin = a; constantMax = b; }
            public MinMaxCurve(float m, AnimationCurve c) { constant = 0; mode = 0; constantMin = constantMax = m; }
            public float constant, constantMin, constantMax;
            public ParticleSystemCurveMode mode;
            public static implicit operator MinMaxCurve(float c) { return new MinMaxCurve(c); }
        }
        public struct MinMaxGradient
        {
            public MinMaxGradient(Color c) { color = c; mode = 0; colorMin = colorMax = c; gradient = null; }
            public MinMaxGradient(Color a, Color b) { color = a; mode = 0; colorMin = a; colorMax = b; gradient = null; }
            public MinMaxGradient(Gradient g) { color = Color.white; mode = 0; colorMin = colorMax = Color.white; gradient = g; }
            public Color color, colorMin, colorMax;
            public Gradient gradient;
            public ParticleSystemGradientMode mode { get; set; }
            public static implicit operator MinMaxGradient(Color c) { return new MinMaxGradient(c); }
            public static implicit operator MinMaxGradient(Gradient g) { return new MinMaxGradient(g); }
        }
        public struct Burst { public Burst(float t, short c) { } public Burst(float t, short a, short b) { } }
        public struct MainModule
        {
            public float duration { get; set; }
            public bool loop { get; set; }
            public bool prewarm { get; set; }
            public MinMaxCurve startDelay { get; set; }
            public MinMaxCurve startLifetime { get; set; }
            public MinMaxCurve startSpeed { get; set; }
            public MinMaxCurve startSize { get; set; }
            public MinMaxCurve startRotation { get; set; }
            public MinMaxGradient startColor { get; set; }
            public MinMaxCurve gravityModifier { get; set; }
            public float gravityModifierMultiplier { get; set; }
            public ParticleSystemSimulationSpace simulationSpace { get; set; }
            public float simulationSpeed { get; set; }
            public bool useUnscaledTime { get; set; }
            public bool playOnAwake { get; set; }
            public int maxParticles { get; set; }
            public ParticleSystemScalingMode scalingMode { get; set; }
            public ParticleSystemStopAction stopAction { get; set; }
            public float startSizeMultiplier { get; set; }
            public float startSpeedMultiplier { get; set; }
            public float startLifetimeMultiplier { get; set; }
        }
        public struct EmissionModule
        {
            public bool enabled { get; set; }
            public MinMaxCurve rateOverTime { get; set; }
            public MinMaxCurve rateOverDistance { get; set; }
            public float rateOverTimeMultiplier { get; set; }
            public void SetBursts(Burst[] b) { }
        }
        public struct ShapeModule
        {
            public bool enabled { get; set; }
            public ParticleSystemShapeType shapeType { get; set; }
            public float radius { get; set; }
            public float angle { get; set; }
            public float arc { get; set; }
            public Vector3 scale { get; set; }
            public Vector3 position { get; set; }
            public Vector3 rotation { get; set; }
            public float radiusThickness { get; set; }
        }
        public struct ColorOverLifetimeModule { public bool enabled { get; set; } public MinMaxGradient color { get; set; } }
        public struct SizeOverLifetimeModule { public bool enabled { get; set; } public MinMaxCurve size { get; set; } }
        public struct RotationOverLifetimeModule { public bool enabled { get; set; } public MinMaxCurve z { get; set; } }
        public struct VelocityOverLifetimeModule { public bool enabled { get; set; } public MinMaxCurve x { get; set; } public MinMaxCurve y { get; set; } public MinMaxCurve z { get; set; } public ParticleSystemSimulationSpace space { get; set; } }
        public struct NoiseModule { public bool enabled { get; set; } public MinMaxCurve strength { get; set; } public float frequency { get; set; } public MinMaxCurve scrollSpeed { get; set; } }
        public struct TrailModule { public bool enabled { get; set; } }
    }
    public enum ParticleSystemCurveMode { Constant, Curve, TwoCurves, TwoConstants }
    public enum ParticleSystemGradientMode { Color, Gradient, TwoColors, TwoGradients, RandomColor }
    public enum ParticleSystemSimulationSpace { Local, World, Custom }
    public enum ParticleSystemScalingMode { Hierarchy, Local, Shape }
    public enum ParticleSystemStopAction { None, Disable, Destroy, Callback }
    public enum ParticleSystemStopBehavior { StopEmittingAndClear, StopEmitting }
    public enum ParticleSystemShapeType { Sphere = 0, Hemisphere = 2, Cone = 4, Box = 5, Mesh = 6, Circle = 10, Edge = 12 }
    public enum ParticleSystemRenderMode { Billboard, Stretch, HorizontalBillboard, VerticalBillboard, Mesh, None }
    public class ParticleSystemRenderer : Renderer
    {
        public ParticleSystemRenderMode renderMode { get; set; }
        public Mesh mesh { get; set; }
        public float lengthScale { get; set; }
        public float velocityScale { get; set; }
        public float minParticleSize { get; set; }
        public float maxParticleSize { get; set; }
        public Material trailMaterial { get; set; }
    }

    public enum SendMessageOptions { RequireReceiver, DontRequireReceiver }
    public class Canvas : Behaviour
    {
        public RenderMode renderMode { get; set; }
        public int sortingOrder { get; set; }
        public Camera worldCamera { get; set; }
        public float planeDistance { get; set; }
        public bool isRootCanvas { get { return true; } }
        public bool overrideSorting { get; set; }
        public float scaleFactor { get; set; }
        public Canvas rootCanvas { get { return this; } }
        public bool pixelPerfect { get; set; }
        public static void ForceUpdateCanvases() { }
    }
    public enum RenderMode { ScreenSpaceOverlay, ScreenSpaceCamera, WorldSpace }
    public class CanvasGroup : Behaviour { public float alpha { get; set; } public bool interactable { get; set; } public bool blocksRaycasts { get; set; } public bool ignoreParentGroups { get; set; } }
    public class CanvasRenderer : Component { public void SetAlpha(float a) { } public float GetAlpha() { return 1; } }
    public struct UIVertex { }

    [AttributeUsage(AttributeTargets.All)] public class SerializeField : Attribute { }
    [AttributeUsage(AttributeTargets.All)] public class HideInInspector : Attribute { }
    [AttributeUsage(AttributeTargets.All)] public class TooltipAttribute : Attribute { public TooltipAttribute(string t) { } }
    [AttributeUsage(AttributeTargets.All)] public class HeaderAttribute : Attribute { public HeaderAttribute(string t) { } }
    [AttributeUsage(AttributeTargets.All)] public class RangeAttribute : Attribute { public RangeAttribute(float a, float b) { } }
    [AttributeUsage(AttributeTargets.All)] public class MinAttribute : Attribute { public MinAttribute(float a) { } }
    [AttributeUsage(AttributeTargets.All)] public class SpaceAttribute : Attribute { public SpaceAttribute() { } public SpaceAttribute(float h) { } }
    [AttributeUsage(AttributeTargets.All)] public class TextAreaAttribute : Attribute { public TextAreaAttribute() { } public TextAreaAttribute(int a, int b) { } }
    [AttributeUsage(AttributeTargets.All)] public class MultilineAttribute : Attribute { public MultilineAttribute() { } }
    [AttributeUsage(AttributeTargets.All)] public class ContextMenu : Attribute { public ContextMenu(string t) { } }
    [AttributeUsage(AttributeTargets.All)] public class ExecuteInEditMode : Attribute { }
    [AttributeUsage(AttributeTargets.All)] public class ExecuteAlways : Attribute { }
    [AttributeUsage(AttributeTargets.All)] public class DisallowMultipleComponent : Attribute { }
    [AttributeUsage(AttributeTargets.All)] public class RequireComponent : Attribute { public Type m_Type0, m_Type1, m_Type2; public RequireComponent(Type t) { } public RequireComponent(Type a, Type b) { } public RequireComponent(Type a, Type b, Type c) { } }
    [AttributeUsage(AttributeTargets.All)] public class DefaultExecutionOrder : Attribute { public DefaultExecutionOrder(int o) { } }
    [AttributeUsage(AttributeTargets.All)] public class AddComponentMenu : Attribute { public AddComponentMenu(string m) { } }
    [AttributeUsage(AttributeTargets.All)] public class CreateAssetMenuAttribute : Attribute { public string fileName, menuName; public int order; }
    [AttributeUsage(AttributeTargets.All)] public class ColorUsageAttribute : Attribute { public ColorUsageAttribute(bool a) { } public ColorUsageAttribute(bool a, bool b) { } }
    [AttributeUsage(AttributeTargets.All)] public class RuntimeInitializeOnLoadMethodAttribute : Attribute { public RuntimeInitializeOnLoadMethodAttribute() { } public RuntimeInitializeOnLoadMethodAttribute(RuntimeInitializeLoadType t) { } }
    public enum RuntimeInitializeLoadType { AfterSceneLoad, BeforeSceneLoad, AfterAssembliesLoaded, BeforeSplashScreen, SubsystemRegistration }
    public class GUIStyle { public GUIStyle() { } public GUIStyle(GUIStyle s) { } public int fontSize; public FontStyle fontStyle; public TextAnchor alignment; public GUIStyleState normal = new GUIStyleState(); public bool wordWrap; public bool richText; }
    public class GUIStyleState { public Color textColor; public Texture2D background; }
    public static class GUI
    {
        public static Color color { get; set; }
        public static GUISkin skin { get { return null; } }
        public static void Label(Rect r, string t) { }
        public static void Label(Rect r, string t, GUIStyle s) { }
        public static void Box(Rect r, string t) { }
        public static void DrawTexture(Rect r, Texture t) { }
        public static bool Button(Rect r, string t) { return false; }
    }
    public class GUISkin : ScriptableObject { public GUIStyle label, box, button; }
    public class GUIContent { public GUIContent() { } public GUIContent(string t) { } }
}

namespace UnityEngine.Audio { public class AudioMixerGroup : Object { } public class AudioMixer : Object { } }
namespace UnityEngine.VFX { public class VisualEffect : Behaviour { } }

namespace UnityEngine.Rendering
{
    public struct ScriptableRenderContext { }
    public static class RenderPipelineManager { public static event System.Action<ScriptableRenderContext, UnityEngine.Camera> beginCameraRendering, endCameraRendering; static void N() { beginCameraRendering?.Invoke(default(ScriptableRenderContext), null); endCameraRendering?.Invoke(default(ScriptableRenderContext), null); } }

    public enum AmbientMode { Skybox, Trilight, Flat = 3, Custom }
    public enum DefaultReflectionMode { Skybox, Custom }
    public enum ShadowCastingMode { Off, On, TwoSided, ShadowsOnly }
    public enum LightProbeUsage { Off, BlendProbes, UseProxyVolume, CustomProvided = 4 }
    public enum ReflectionProbeUsage { Off, BlendProbes, BlendProbesAndSkybox, Simple }
    public enum ReflectionProbeMode { Baked, Realtime, Custom }
    public enum ReflectionProbeRefreshMode { OnAwake, EveryFrame, ViaScripting }
    public enum ReflectionProbeTimeSlicingMode { AllFacesAtOnce, IndividualFaces, NoTimeSlicing }
    public enum IndexFormat { UInt16, UInt32 }
    public enum BlendMode { Zero, One, DstColor, SrcColor, OneMinusDstColor, SrcAlpha, OneMinusSrcColor, DstAlpha, OneMinusDstAlpha, SrcAlphaSaturate, OneMinusSrcAlpha }
    public enum CullMode { Off, Front, Back }
    public enum CompareFunction { Disabled, Never, Less, Equal, LessEqual, Greater, NotEqual, GreaterEqual, Always }
    public class GraphicsSettings { public static Object renderPipelineAsset { get { return null; } } public static Object currentRenderPipeline { get { return null; } } public static Object defaultRenderPipeline { get { return null; } } }
    public enum RenderQueue { Background = 1000, Geometry = 2000, AlphaTest = 2450, GeometryLast = 2500, Transparent = 3000, Overlay = 4000 }
}

namespace UnityEngine.SceneManagement
{
    public struct Scene
    {
        public string name { get { return ""; } }
        public string path { get { return ""; } }
        public int buildIndex { get { return 0; } }
        public bool isLoaded { get { return true; } }
        public int handle { get { return 0; } }
        public bool IsValid() { return true; }
        public GameObject[] GetRootGameObjects() { return null; }
        public int rootCount { get { return 0; } }
        public static bool operator ==(Scene a, Scene b) { return true; }
        public static bool operator !=(Scene a, Scene b) { return false; }
        public override bool Equals(object o) { return false; }
        public override int GetHashCode() { return 0; }
    }
    public enum LoadSceneMode { Single, Additive }
    public static class SceneManager
    {
        public static int sceneCount { get { return 0; } }
        public static int sceneCountInBuildSettings { get { return 0; } }
        public static Scene GetActiveScene() { return default(Scene); }
        public static Scene GetSceneAt(int i) { return default(Scene); }
        public static Scene GetSceneByName(string n) { return default(Scene); }
        public static bool SetActiveScene(Scene s) { return true; }
        public static void LoadScene(string n) { }
        public static void LoadScene(int n) { }
        public static void LoadScene(string n, LoadSceneMode m) { }
        public static AsyncOperation LoadSceneAsync(string n) { return null; }
        public static AsyncOperation LoadSceneAsync(int n) { return null; }
        public static AsyncOperation LoadSceneAsync(string n, LoadSceneMode m) { return null; }
        public static AsyncOperation UnloadSceneAsync(string n) { return null; }
        public static AsyncOperation UnloadSceneAsync(Scene s) { return null; }
        public static Scene CreateScene(string n) { return default(Scene); }
        public static void MoveGameObjectToScene(GameObject g, Scene s) { }
        public static event Action<Scene, LoadSceneMode> sceneLoaded;
        public static event Action<Scene> sceneUnloaded;
        public static event Action<Scene, Scene> activeSceneChanged;
    }
}

namespace UnityEngine.EventSystems
{
    public class UIBehaviour : MonoBehaviour { protected virtual void Awake() { } protected virtual void OnEnable() { } protected virtual void OnDisable() { } protected virtual void Start() { } protected virtual void OnDestroy() { } public virtual bool IsActive() { return true; } }
    public class BaseEventData { public GameObject selectedObject { get; set; } public void Use() { } }
    public class PointerEventData : BaseEventData
    {
        public PointerEventData(EventSystem es) { }
        public enum InputButton { Left, Right, Middle }
        public Vector2 position { get; set; }
        public Vector2 delta { get; set; }
        public Vector2 scrollDelta { get; set; }
        public InputButton button { get; set; }
        public GameObject pointerEnter { get; set; }
        public GameObject pointerPress { get; set; }
        public Camera pressEventCamera { get { return null; } }
        public Camera enterEventCamera { get { return null; } }
        public bool dragging { get; set; }
        public int clickCount { get; set; }
    }
    public class AxisEventData : BaseEventData { public Vector2 moveVector { get; set; } public MoveDirection moveDir { get; set; } }
    public enum MoveDirection { Left, Up, Right, Down, None }
    public interface IEventSystemHandler { }
    public interface IPointerEnterHandler : IEventSystemHandler { void OnPointerEnter(PointerEventData e); }
    public interface IPointerExitHandler : IEventSystemHandler { void OnPointerExit(PointerEventData e); }
    public interface IPointerDownHandler : IEventSystemHandler { void OnPointerDown(PointerEventData e); }
    public interface IPointerUpHandler : IEventSystemHandler { void OnPointerUp(PointerEventData e); }
    public interface IPointerClickHandler : IEventSystemHandler { void OnPointerClick(PointerEventData e); }
    public interface IBeginDragHandler : IEventSystemHandler { void OnBeginDrag(PointerEventData e); }
    public interface IDragHandler : IEventSystemHandler { void OnDrag(PointerEventData e); }
    public interface IEndDragHandler : IEventSystemHandler { void OnEndDrag(PointerEventData e); }
    public interface IScrollHandler : IEventSystemHandler { void OnScroll(PointerEventData e); }
    public interface ISelectHandler : IEventSystemHandler { void OnSelect(BaseEventData e); }
    public interface IDeselectHandler : IEventSystemHandler { void OnDeselect(BaseEventData e); }
    public interface ISubmitHandler : IEventSystemHandler { void OnSubmit(BaseEventData e); }
    public interface ICancelHandler : IEventSystemHandler { void OnCancel(BaseEventData e); }
    public interface IMoveHandler : IEventSystemHandler { void OnMove(AxisEventData e); }
    public class EventSystem : UIBehaviour
    { public bool alreadySelecting { get; }
        public static EventSystem current { get; set; }
        public GameObject currentSelectedGameObject { get { return null; } }
        public GameObject firstSelectedGameObject { get; set; }
        public bool sendNavigationEvents { get; set; }
        public void SetSelectedGameObject(GameObject g) { }
        public bool IsPointerOverGameObject() { return false; }
        public void RaycastAll(PointerEventData e, System.Collections.Generic.List<RaycastResult> r) { }
    }
    public struct RaycastResult { public GameObject gameObject { get; set; } public float distance; public int depth; public int sortingOrder; }
    public class BaseInputModule : UIBehaviour { }
    public class StandaloneInputModule : BaseInputModule { public string horizontalAxis, verticalAxis, submitButton, cancelButton; }
    public class BaseRaycaster : UIBehaviour { }
    public class PhysicsRaycaster : BaseRaycaster { }
}

namespace UnityEngine.UI
{
    using UnityEngine.EventSystems;
    using UnityEngine.Events;
    public class Graphic : UIBehaviour
    {
        public Color color { get; set; }
        public Material material { get; set; }
        public bool raycastTarget { get; set; }
        public RectTransform rectTransform { get { return null; } }
        public Canvas canvas { get { return null; } }
        public CanvasRenderer canvasRenderer { get { return null; } }
        public Vector4 raycastPadding { get; set; }
        public bool maskable { get; set; }
        public virtual void SetAllDirty() { }
        public virtual void SetVerticesDirty() { }
        public virtual void SetMaterialDirty() { }
        public void CrossFadeAlpha(float a, float d, bool i) { }
        public void CrossFadeColor(Color c, float d, bool i, bool a) { }
    }
    public class MaskableGraphic : Graphic { }
    public class Image : MaskableGraphic
    {
        public enum Type { Simple, Sliced, Tiled, Filled }
        public enum FillMethod { Horizontal, Vertical, Radial90, Radial180, Radial360 }
        public enum OriginHorizontal { Left, Right }
        public enum OriginVertical { Bottom, Top }
        public enum Origin90 { BottomLeft, TopLeft, TopRight, BottomRight }
        public enum Origin180 { Bottom, Left, Top, Right }
        public enum Origin360 { Bottom, Right, Top, Left }
        public Sprite sprite { get; set; }
        public Sprite overrideSprite { get; set; }
        public Type type { get; set; }
        public FillMethod fillMethod { get; set; }
        public int fillOrigin { get; set; }
        public float fillAmount { get; set; }
        public bool fillClockwise { get; set; }
        public bool fillCenter { get; set; }
        public bool preserveAspect { get; set; }
        public float pixelsPerUnitMultiplier { get; set; }
        public bool useSpriteMesh { get; set; }
        public void SetNativeSize() { }
    }
    public class RawImage : MaskableGraphic { public Texture texture { get; set; } public Rect uvRect { get; set; } public void SetNativeSize() { } }
    public class Text : MaskableGraphic
    {
        public string text { get; set; }
        public Font font { get; set; }
        public int fontSize { get; set; }
        public FontStyle fontStyle { get; set; }
        public TextAnchor alignment { get; set; }
        public HorizontalWrapMode horizontalOverflow { get; set; }
        public VerticalWrapMode verticalOverflow { get; set; }
        public float lineSpacing { get; set; }
        public bool supportRichText { get; set; }
        public bool resizeTextForBestFit { get; set; }
        public int resizeTextMinSize { get; set; }
        public int resizeTextMaxSize { get; set; }
        public bool alignByGeometry { get; set; }
        public float preferredWidth { get { return 0; } }
        public float preferredHeight { get { return 0; } }
    }
    public class BaseMeshEffect : UIBehaviour { }
    public class Shadow : BaseMeshEffect { public Color effectColor { get; set; } public Vector2 effectDistance { get; set; } public bool useGraphicAlpha { get; set; } }
    public class Outline : Shadow { }
    public class Mask : UIBehaviour { public bool showMaskGraphic { get; set; } }
    public class RectMask2D : UIBehaviour { }
    public struct ColorBlock { public Color normalColor { get; set; } public Color highlightedColor { get; set; } public Color pressedColor { get; set; } public Color selectedColor { get; set; } public Color disabledColor { get; set; } public float colorMultiplier { get; set; } public float fadeDuration { get; set; } public static ColorBlock defaultColorBlock; }
    public struct Navigation
    {
        public enum Mode { None = 0, Horizontal = 1, Vertical = 2, Automatic = 3, Explicit = 4 }
        public Mode mode { get; set; }
        public Selectable selectOnUp { get; set; }
        public Selectable selectOnDown { get; set; }
        public Selectable selectOnLeft { get; set; }
        public Selectable selectOnRight { get; set; }
        public static Navigation defaultNavigation { get { return default(Navigation); } }
    }
    public class Selectable : UIBehaviour
    {
        public bool interactable { get; set; }
        public Graphic targetGraphic { get; set; }
        public ColorBlock colors { get; set; }
        public Navigation navigation { get; set; }
        public Transition transition { get; set; }
        public Image image { get; set; }
        public virtual void Select() { }
        public enum Transition { None, ColorTint, SpriteSwap, Animation }
    }
    public class Button : Selectable
    {
        public class ButtonClickedEvent : UnityEvent { }
        public ButtonClickedEvent onClick { get; set; }
    }
    public class Toggle : Selectable
    {
        public class ToggleEvent : UnityEvent<bool> { }
        public bool isOn { get; set; }
        public ToggleEvent onValueChanged { get; set; }
        public Graphic graphic { get; set; }
    }
    public class Slider : Selectable
    {
        public class SliderEvent : UnityEvent<float> { }
        public float value { get; set; }
        public float minValue { get; set; }
        public float maxValue { get; set; }
        public bool wholeNumbers { get; set; }
        public SliderEvent onValueChanged { get; set; }
        public RectTransform fillRect { get; set; }
        public RectTransform handleRect { get; set; }
        public Direction direction { get; set; }
        public enum Direction { LeftToRight, RightToLeft, BottomToTop, TopToBottom }
    }
    public class InputField : Selectable
    {
        public class SubmitEvent : UnityEvent<string> { }
        public class OnChangeEvent : UnityEvent<string> { }
        public enum ContentType { Standard, Autocorrected, IntegerNumber, DecimalNumber, Alphanumeric, Name, EmailAddress, Password, Pin, Custom }
        public enum LineType { SingleLine, MultiLineSubmit, MultiLineNewline }
        public string text { get; set; }
        public Text textComponent { get; set; }
        public Graphic placeholder { get; set; }
        public int characterLimit { get; set; }
        public ContentType contentType { get; set; }
        public LineType lineType { get; set; }
        public Color caretColor { get; set; }
        public bool customCaretColor { get; set; }
        public Color selectionColor { get; set; }
        public int caretWidth { get; set; }
        public bool isFocused { get { return false; } }
        public SubmitEvent onEndEdit { get; set; }
        public OnChangeEvent onValueChanged { get; set; }
        public void ActivateInputField() { }
        public void DeactivateInputField() { }
    }
    public class ScrollRect : UIBehaviour
    {
        public RectTransform content { get; set; }
        public RectTransform viewport { get; set; }
        public bool horizontal { get; set; }
        public bool vertical { get; set; }
        public float scrollSensitivity { get; set; }
        public Vector2 normalizedPosition { get; set; }
        public float verticalNormalizedPosition { get; set; }
        public float horizontalNormalizedPosition { get; set; }
        public MovementType movementType { get; set; }
        public float elasticity { get; set; }
        public bool inertia { get; set; }
        public float decelerationRate { get; set; }
        public Scrollbar verticalScrollbar { get; set; }
        public enum MovementType { Unrestricted, Elastic, Clamped }
    }
    public class Scrollbar : Selectable { public float value { get; set; } public float size { get; set; } }
    public class Dropdown : Selectable { }
    public class CanvasScaler : UIBehaviour
    {
        public enum ScaleMode { ConstantPixelSize, ScaleWithScreenSize, ConstantPhysicalSize }
        public enum ScreenMatchMode { MatchWidthOrHeight, Expand, Shrink }
        public ScaleMode uiScaleMode { get; set; }
        public Vector2 referenceResolution { get; set; }
        public ScreenMatchMode screenMatchMode { get; set; }
        public float matchWidthOrHeight { get; set; }
    }
    public class GraphicRaycaster : BaseRaycaster { }
    public class LayoutElement : UIBehaviour { public float minWidth, minHeight, preferredWidth, preferredHeight, flexibleWidth, flexibleHeight; public bool ignoreLayout; }
    public class LayoutGroup : UIBehaviour { public RectOffset padding { get; set; } public TextAnchor childAlignment { get; set; } }
    public class HorizontalOrVerticalLayoutGroup : LayoutGroup { public float spacing { get; set; } public bool childControlWidth { get; set; } public bool childControlHeight { get; set; } public bool childForceExpandWidth { get; set; } public bool childForceExpandHeight { get; set; } }
    public class VerticalLayoutGroup : HorizontalOrVerticalLayoutGroup { }
    public class HorizontalLayoutGroup : HorizontalOrVerticalLayoutGroup { }
    public class GridLayoutGroup : LayoutGroup { public Vector2 cellSize { get; set; } public Vector2 spacing { get; set; } }
    public class ContentSizeFitter : UIBehaviour { public enum FitMode { Unconstrained, MinSize, PreferredSize } public FitMode horizontalFit { get; set; } public FitMode verticalFit { get; set; } }
    public class AspectRatioFitter : UIBehaviour { public enum AspectMode { None, WidthControlsHeight, HeightControlsWidth, FitInParent, EnvelopeParent } public AspectMode aspectMode { get; set; } public float aspectRatio { get; set; } }
    public static class LayoutRebuilder { public static void ForceRebuildLayoutImmediate(RectTransform r) { } }
}
namespace UnityEngine { public class RectOffset { public RectOffset() { } public RectOffset(int a, int b, int c, int d) { } public int left, right, top, bottom; } }

namespace UnityEngine.Events
{
    public delegate void UnityAction();
    public delegate void UnityAction<T0>(T0 a);
    public delegate void UnityAction<T0, T1>(T0 a, T1 b);
    public class UnityEventBase { public void RemoveAllListeners() { } }
    public class UnityEvent : UnityEventBase { public void AddListener(UnityAction a) { } public void RemoveListener(UnityAction a) { } public void Invoke() { } }
    public class UnityEvent<T0> : UnityEventBase { public void AddListener(UnityAction<T0> a) { } public void RemoveListener(UnityAction<T0> a) { } public void Invoke(T0 a) { } }
}

namespace UnityEngine.Playables
{
    public class PlayableDirector : Behaviour
    {
        public double time { get; set; }
        public double duration { get { return 0; } }
        public PlayState state { get { return 0; } }
        public void Play() { }
        public void Stop() { }
        public void Pause() { }
        public void Resume() { }
        public void Evaluate() { }
    }
    public enum PlayState { Paused, Playing }
}

// v0.8f: volumes de pós-processamento do URP (bloom da garagem de teste)
namespace UnityEngine.Rendering
{
    public class VolumeParameter<T> { public T value; public void Override(T v) { value = v; } }
    public class FloatParameter : VolumeParameter<float> { }
    public class MinFloatParameter : FloatParameter { }
    public class ClampedFloatParameter : FloatParameter { }
    public class ColorParameter : VolumeParameter<Color> { }
    public class Vector4Parameter : VolumeParameter<Vector4> { }   // v0.9u
    public class VolumeComponent : ScriptableObject { public bool active; }
    public class VolumeProfile : ScriptableObject { public T Add<T>(bool overrides = false) where T : VolumeComponent { return null; } }
    public class Volume : MonoBehaviour { public bool isGlobal; public float priority; public float weight; public VolumeProfile profile; public VolumeProfile sharedProfile; }
}
namespace UnityEngine.Rendering.Universal
{
    public class Bloom : UnityEngine.Rendering.VolumeComponent { public UnityEngine.Rendering.MinFloatParameter threshold; public UnityEngine.Rendering.MinFloatParameter intensity; public UnityEngine.Rendering.ClampedFloatParameter scatter; public UnityEngine.Rendering.ColorParameter tint; }
    public class ColorAdjustments : UnityEngine.Rendering.VolumeComponent { public UnityEngine.Rendering.FloatParameter postExposure; public UnityEngine.Rendering.ClampedFloatParameter contrast; public UnityEngine.Rendering.ColorParameter colorFilter; public UnityEngine.Rendering.ClampedFloatParameter hueShift; public UnityEngine.Rendering.ClampedFloatParameter saturation; }
    public class Vignette : UnityEngine.Rendering.VolumeComponent { public UnityEngine.Rendering.ColorParameter color; public UnityEngine.Rendering.ClampedFloatParameter intensity; public UnityEngine.Rendering.ClampedFloatParameter smoothness; }
    public enum TonemappingMode { None, Neutral, ACES }   // v0.9u
    public class TonemappingModeParameter : UnityEngine.Rendering.VolumeParameter<TonemappingMode> { }
    public class Tonemapping : UnityEngine.Rendering.VolumeComponent { public TonemappingModeParameter mode; }
    public class WhiteBalance : UnityEngine.Rendering.VolumeComponent { public UnityEngine.Rendering.ClampedFloatParameter temperature; public UnityEngine.Rendering.ClampedFloatParameter tint; }
    public class LiftGammaGain : UnityEngine.Rendering.VolumeComponent { public UnityEngine.Rendering.Vector4Parameter lift; public UnityEngine.Rendering.Vector4Parameter gamma; public UnityEngine.Rendering.Vector4Parameter gain; }
    public class UniversalRenderPipelineAsset : ScriptableObject { public float renderScale { get; set; } public float shadowDistance { get; set; } public int shadowCascadeCount { get; set; } public int msaaSampleCount { get; set; } }   // V2.1r
    public abstract class ScriptableRendererFeature : ScriptableObject { public bool isActive { get { return true; } } public void SetActive(bool active) { } }
    public class UniversalAdditionalCameraData : MonoBehaviour { public bool renderShadows { get; set; }  public bool renderPostProcessing { get; set; } }
    public static class CameraExtensions { public static UniversalAdditionalCameraData GetUniversalAdditionalCameraData(this Camera c) { return null; } }
}

namespace TMPro { public class TMP_Text : UnityEngine.Behaviour { public string text { get; set; } } }

namespace Unity.Collections.LowLevel.Unsafe { public static class UnsafeUtility { } }
namespace UnityEngine { public struct Pose { public Vector3 position; public Quaternion rotation; public Pose(Vector3 position, Quaternion rotation) { this.position = position; this.rotation = rotation; } } }   // V2.2
