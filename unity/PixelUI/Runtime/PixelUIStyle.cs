using UnityEngine;

namespace PixelUI
{
    /// <summary>Whose screen it is: the colour and the pictures on stamps, gauge and seals.</summary>
    public enum PixelPerson { Captain, Courier }
    /// <summary>Combat screen. Tag: one tag stuck to the corner. Hanging: small tags on a string. Bare: no paper behind.</summary>
    public enum HudLayout { Tag, Hanging, Bare }
    public enum DialogueWindow { ParcelTag, ShipLamps, RainLedge }
    public enum TextSpeed { Slow, Normal, Fast, AtOnce }
    public enum PixelLanguage { Korean, English }
    /// <summary>A switch: does the player see it in the settings, and is it on at first?</summary>
    public enum Offer { AskOn, AskOff, AlwaysOn, AlwaysOff }

    /// <summary>
    /// What the makers of a game decide beforehand: which looks the player may choose from, and which one is set at first.
    /// Create > Pixel UI > Style. Name it PixelUIStyle and put it into a Resources folder, or give it to the PixelScreen.
    /// </summary>
    [CreateAssetMenu(menuName = "Pixel UI/Style", fileName = "PixelUIStyle")]
    public class PixelUIStyle : ScriptableObject
    {
        [Header("Combat screen")]
        [Tooltip("Set at first")] public HudLayout hud = HudLayout.Tag;
        [Tooltip("What the player may choose from. With fewer than two, the line is not in the settings")] public HudLayout[] huds = { HudLayout.Tag, HudLayout.Hanging, HudLayout.Bare };
        [Header("Dialogue window")]
        [Tooltip("Set at first")] public DialogueWindow dialogue = DialogueWindow.ParcelTag;
        [Tooltip("What the player may choose from")] public DialogueWindow[] dialogues = { DialogueWindow.ParcelTag, DialogueWindow.ShipLamps, DialogueWindow.RainLedge };
        [Tooltip("Set at first")] public TextSpeed textSpeed = TextSpeed.Normal;
        [Tooltip("What the player may choose from")] public TextSpeed[] textSpeeds = { TextSpeed.Slow, TextSpeed.Normal, TextSpeed.Fast, TextSpeed.AtOnce };
        [Tooltip("People stand beside the dialogue window")] public bool portraits = true;
        [Tooltip("Empty: the one of this package")] public PixelPortrait captain;
        [Tooltip("Empty: the one of this package")] public PixelPortrait courier;
        [Header("Switches")]
        public Offer clock = Offer.AskOn;
        [Tooltip("The small tags that explain a key")] public Offer hints = Offer.AskOn;
        [Tooltip("The screen shakes at a blow. Ask PixelChoices.Shake for your camera too")] public Offer shake = Offer.AskOn;
        [Header("Words")]
        [Tooltip("Of the settings")] public PixelLanguage language = PixelLanguage.Korean;
        [Tooltip("Empty: Galmuri. A pixel font of 15 px")] public Font body;
        [Tooltip("Empty: Galmuri. 12 px, bold")] public Font bold;
        [Tooltip("Empty: Galmuri. 12 px")] public Font small;
        [Header("Saving")]
        [Tooltip("Choices are kept in PlayerPrefs under this name. Empty: they are forgotten")] public string saveAs = "PixelUI";
    }
}
