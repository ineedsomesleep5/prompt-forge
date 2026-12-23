// Connects QualitySettler to Unity's quality levels. Put it on the menu scene and disable it during rounds.
using UnityEngine;

namespace Forge
{
    public class QualityDriver : MonoBehaviour
    {
        [Tooltip("Frame time to hold in milliseconds. 16.7 is 60 a second.")] public float frameMs = 16.7f;
        QualitySettler settler;
        readonly FrameTiming[] timing = new FrameTiming[1];

        void OnEnable()
        {
            if (settler == null) settler = new QualitySettler(Application.isMobilePlatform ? 0 : QualitySettings.GetQualityLevel(), QualitySettings.count, frameMs);
            else settler.Rest();
            QualitySettings.SetQualityLevel(settler.Level, true);
        }

        void Update()
        {
            FrameTimingManager.CaptureFrameTimings();
            float gpu = FrameTimingManager.GetLatestTimings(1, timing) > 0 ? (float)timing[0].gpuFrameTime : 0;
            if (settler.Add(Time.unscaledDeltaTime * 1000, Application.isFocused, gpu))
                QualitySettings.SetQualityLevel(settler.Level, true);
        }
    }
}
