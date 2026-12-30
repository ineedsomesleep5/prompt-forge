# Closing Time delivery checks

These checks are for the original film in the release. The paths below refer to production files. Intermediate reports and frame receipts stay in the working folder.

closing-time.mp4 · 2026-12-30T04:32:34-06:00 · 152,416,931 bytes · SHA-256 `55c86b049461f8cb4567de5dbaafa2ecee16466acde1536bf65e7e7bb2707aae`

- Decoded 1440 frames. Incorrect timestamps 0. Blank frames 0. Fast start True.
- Integrated loudness -16.61 LUFS and true peak -2.66 dBTP after AAC decoding.
- First frame 49.11 mean display luma, last 77.95 on a 0–255 scale. Decoded first frame in review/f0001.png.
- Largest mean luma step 16.29 at f684. Unmatched brightness changes [].
- Maximum opposing changes within 24 frames covering at least 75% of frame was 0 pairs. At 25% coverage it was 0. Calculated on 160×90 area averages from decoded video luma with a threshold of 25/255 in the same direction. This is a production screen for sudden flashes.
- Peak consecutive 24 video packets 23.796 Mbit. Contact sheet from decoded frames 1, 111, 181, 313, 385, 457, 529, 692, 781, 985, 1177, 1345. Stills preserve the matching pre-encode PNGs.
- Automated exceptions none. Manual review recorded separately.

## ffprobe

```json
{
  "programs": [],
  "stream_groups": [],
  "streams": [
    {
      "index": 0,
      "codec_name": "h264",
      "profile": "High",
      "codec_type": "video",
      "width": 1920,
      "height": 1080,
      "sample_aspect_ratio": "1:1",
      "pix_fmt": "yuv420p",
      "level": 41,
      "color_range": "tv",
      "color_space": "bt709",
      "color_transfer": "bt709",
      "color_primaries": "bt709",
      "r_frame_rate": "24/1",
      "avg_frame_rate": "24/1",
      "time_base": "1/24000",
      "start_time": "0.000000",
      "duration": "60.000000",
      "bit_rate": "20000982",
      "nb_frames": "1440"
    },
    {
      "index": 1,
      "codec_name": "aac",
      "profile": "LC",
      "codec_type": "audio",
      "sample_rate": "48000",
      "channels": 2,
      "channel_layout": "stereo",
      "r_frame_rate": "0/0",
      "avg_frame_rate": "0/0",
      "time_base": "1/48000",
      "start_time": "0.000000",
      "duration": "60.000000",
      "bit_rate": "315583",
      "nb_frames": "2814"
    }
  ],
  "format": {
    "format_name": "mov,mp4,m4a,3gp,3g2,mj2",
    "start_time": "0.000000",
    "duration": "60.000000",
    "size": "152416931",
    "bit_rate": "20322257"
  }
}
```

## Render and audio sources

The encoder read sound/final_mix.wav, approved mix v6. SHA-256 before and after encode was `d09a59a143b40ea56c5a6eb1bcc868d9f8bdf2eeaab953129a0d30102bae1c01`.

All ranges are inclusive and numbered from 1. A main frame is one native 1920×1080 Cycles render. The air pass supplies light shafts for selected frames. Samples are per pixel.

| Pass | Worker | Device | Count | Final frames |
|---|---|---|---:|---|
| air | local | OPTIX NVIDIA GeForce RTX 4070 Ti | 701 | 97–290, 690–895, 1140–1440 |
| main | local | OPTIX NVIDIA GeForce RTX 4070 Ti | 1440 | 1–1440 |

### Samples by section

| Source | 96 main | 64 main | 24 air | 12 air |
|---|---|---|---|---|
| A_v2ab | 1–96 | — | — | — |
| B_v2d | 97–210, 216–244, 274–276 | 211–215, 245–273 | — | 97–276 |
| C_v2b | 294–324, 369–396, 418–420 | 277–293, 325–368, 397–417 | 277–290 | — |
| D_v2f | 421–423, 441–468, 473–478, 512–540, 573–576 | 424–440, 469–472, 479–511, 541–572 | — | — |
| E_v2e | 577–628, 668, 680–709, 742–744 | 629–667, 669–679, 710–741 | 690–744 | — |
| F_v2d | 745–747, 753–810, 849–867 | 748–752, 811–848 | — | 745–867 |
| G_v2f | 868–870, 913–1038, 1040, 1102–1104 | 871–912, 1039, 1041–1101 | 868–895 | — |
| H_v2e | 1105–1107, 1129–1440 | 1108–1128 | — | 1140–1440 |

### Replaced frames and retained handles

An earlier production render or approved proof also exists for the following frame numbers. Only the last accepted takes appear in the film. Standalone tests are excluded.

- Main pass 111, 150, 181, 223, 260, 277–303, 313, 345, 385, 419, 421–423, 457, 490, 521, 560, 865–867, 1105–1107, 1190, 1300, 1438–1440.
- Air pass 111, 150, 181, 223, 260, 277–290, 793, 855, 865–867, 1190.

F supplies 745–867, including its handles 865–867 in both passes. G begins at 868. This changes which section supplies those frames along the same continuous camera path. The six replacement hashes are recorded in frames/fg_override.json.

### Changes after the section files were sealed

| Section | Applied change |
|---|---|
| A | Local suppression of isolated bright samples on the moving moon reflection, 1–96. |
| B | Headless mannequins. Local moon reflection cleanup, 97–110, including a softer falloff at 98 and 101. The surrounding strike pulses remain. |
| C | Headless mannequins. |
| D | Headless mannequins. Arcade dressing hidden through 475, visible from 476. Frames 574–576 retained the same visible state. Smooth scene-linear gain from 1.000 to 0.977 over 553–576. |
| E | Headless mannequins. |
| F | Headless mannequins. Smooth scene-linear gain from 1.000 to 1.01341 over 844–867. |
| G | Range begins at 868. |
| H | The h_zero lamp correction applies to every main frame. Indirect clamp rises from 4 to 40 over 1106–1200. The light tree switches off at 1345. Replaced 1105–1107, 1190, 1300 and 1438–1440. |

The brightness ramps and local spot cleanup preserve the original EXRs and depth. They precede the final grade and per-frame grain. Lighting changes run after loading the approved section. H air remains independent.

The H diagnostic printed by each corrected main render was `PRE LIGHT h_zero 57 lamps, last zero f1358 clamp 4 to 40 N [(1344, 73), (1345, 36), (1350, 28), (1358, 8)]`.

| Pass | Script ID or adjustment | Applied to frames |
|---|---|---|
| air | headless `a71eadeb23ac` | 97–290, 690–867 |
| grade |  `glint_A` | 1–96 |
| grade |  `glint_B2` | 97, 99–100, 102–110 |
| grade |  `glint_B_rim` | 98, 101 |
| grade |  `trimD_body` | 553–573 |
| grade |  `trimD_tail` | 574–576 |
| grade |  `trimF_body` | 844–861 |
| grade |  `trimF_tail` | 862–867 |
| main | h_zero `148d17a0132e` | 1105–1440 |
| main | headless `a71eadeb23ac` | 97–867 |
| main | arcade `efad862925fe` | 421–573 |

The frame-level manifest is frames/final_manifest.json, SHA-256 `9844738352d9ec2909225904db3dd46e2c26d255c89d88d2bdea65d8472b7bf8`. Each row links the source file and device, render ticket, sample count, main and air hashes, corrections, grade recipe and delivered PNG hash.

### Displayed-frame checks before compression

All 1,439 transitions were measured. The 160×90 Rec.709 luma grid detected 0 opposing pairs per second at 75% coverage and 0 at 25%. Threshold is 25 display levels. Blank frames 0. Whole-frame brightness warnings without a nearby light cue []. The largest mean step was 16.46 at frame 684.

The motion-compensated comparison is in joins/CHECK.md and joins/curve.png. Its more sensitive local peak detector flags 30 changes with no nearby light cue. Moving edges, reflections, occlusion and local sign strikes also produce peaks.

## Listening checks

The three agents used Codex `functions.exec` inline `audio()` with in-memory PCM16 WAV excerpts. All times below are seconds from the start.

- **CAMERA** heard `sound/mix_v5.wav` at 16 kHz mono in 0–8, 7.5–25, 24–42 and 41–60. The drip, ticks, first strike, prominent arcade rattle, booth chirps, music in the wide and last three ticks came through.
- **MIX** heard the v5 AAC in `board/preview/v2.mp4`, the released v6 `sound/final_mix.wav` and the decoded v6 AAC in `final/closing-time.mp4` as 24 kHz stereo feeds in 0–8, 7.65–15.65, 15.35–23.35, 23–31, 30.7–38.7, 38.4–46.4, 46.1–54.1 and 53.75–60. The scrape, four booth chirps, music opening up and shutdown to three ticks were distinct. No unintended cut was heard. MIX also compared `sound/mix_v5.wav` and `sound/mix_v6.wav` at 32 kHz stereo in 7.89–10.75, 19.72–23.72, 36.78–41.73 and 41.51–45.91.
- **FOLEY** compared `sound/mix_v5.wav` and `sound/mix_v6c.wav` (identical to released v6) at 24 kHz mono in 7.75–9.90, 19.55–22.12, 36.45–39.90 and 40.30–43.80, plus each channel separately for 7.75–9.90. FOLEY also heard v6c at 16 kHz mono in 7.20–11.00, 19.15–24.60 and 35.80–46.30. Both comparisons found less repeated clatter and clearer cabinet notes and food-court drip. The first tape sound remains quiet behind the switches.

No human listening or loudspeaker playback took place. The tool excerpts cannot establish stereo imaging by ear or full-bandwidth quality. MIX decoded both AAC tracks with PyAV on one CPU thread.
