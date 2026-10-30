using UnityEngine;

namespace ITMJogo
{
    // v0.6.4: "está longe de todas as câmaras?" — para não animar moedas, caixas, etc. que ninguém está a ver.
    // As posições das câmaras são lidas uma vez por frame.
    public static class ITMPerto
    {
        static int frame = -1;
        static readonly Vector3[] cams = new Vector3[4];
        static int n;

        public static bool Longe(Vector3 p, float dist)
        {
            if (frame != Time.frameCount)
            {
                frame = Time.frameCount;
                n = 0;
                foreach (var c in Camera.allCameras)
                    if (c != null && c.enabled && n < cams.Length) cams[n++] = c.transform.position;
            }
            if (n == 0) return false;
            float d2 = dist * dist;
            for (int i = 0; i < n; i++) if ((cams[i] - p).sqrMagnitude < d2) return false;
            return true;
        }
    }
}
