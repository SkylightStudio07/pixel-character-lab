using UnityEngine;

namespace PixelLight
{
    /// <summary>A light that stands or is carried: a lantern, a fire, the eye of a machine. Put it on an object and move the object.</summary>
    [AddComponentMenu("Pixel Light/Pixel Lamp"), ExecuteAlways]
    public class PixelLamp : MonoBehaviour
    {
        [Tooltip("How far it reaches, in game pixels")] public float radius = 160;
        [Tooltip("1 is a strong lamp")] public float strength = 1.2f;
        public Color colour = new Color(1, .72f, .4f);
        [Tooltip("Walls stop it")] public bool shadow = true;
        void OnEnable() => PixelLights.Add(this);
        void OnDisable() => PixelLights.Remove(this);
        void OnDrawGizmosSelected() { Gizmos.color = colour; Gizmos.DrawWireSphere(transform.position, radius / (PixelLights.Current ? PixelLights.Current.pixelsPerUnit : 16)); }
    }
}
