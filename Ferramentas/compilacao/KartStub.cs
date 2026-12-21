#pragma warning disable 0067, 0649, 0169, 0414
using UnityEngine;
using UnityEngine.Playables;
public enum GameState { Play, Won, Lost }
public class DisplayMessage : MonoBehaviour { public void Display() { } }
public class GameFlowManager : MonoBehaviour
{
    public DisplayMessage winDisplayMessage, loseDisplayMessage;
    public AudioClip victorySound;
    public PlayableDirector raceCountdownTrigger;
    public GameState gameState { get; private set; }
    public KartGame.KartSystems.ArcadeKart playerKart;
}
public class TimeManager : MonoBehaviour { public bool IsFinite { get; private set; } public bool IsOver { get; private set; } public void StartRace() { } public void StopRace() { } }
public class InGameMenuManager : MonoBehaviour { public GameObject menuRoot; }

// v0.9r: KartAnimation (Assets/Karting/.../KartAnimation.cs) — só o que o ITM usa
namespace KartGame.KartSystems
{
    public class KartAnimation : UnityEngine.MonoBehaviour
    {
        [System.Serializable] public class Wheel { public UnityEngine.Transform wheelTransform; }
        public Wheel frontLeftWheel, frontRightWheel, rearLeftWheel, rearRightWheel;
    }
}
namespace KartGame.Track   // V2.1s
{
    public class TimeDisplay : UnityEngine.MonoBehaviour { public UnityEngine.MonoBehaviour bestLapText, currentLapText, finishedLapsParent; }
}

public class UITable : UnityEngine.MonoBehaviour { }
public class ObjectiveHUDManger : UnityEngine.MonoBehaviour { public UITable objectivePanel; }
