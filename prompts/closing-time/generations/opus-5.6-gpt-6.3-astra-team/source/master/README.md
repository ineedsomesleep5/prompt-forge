# CLOSING TIME assembly

Use PowerShell in the project root. These commands use the shared CPU and GPU queues. Run one Blender at a time per seat.

    $py='{{PYTHON}}'
    & $py tools/bl.py build CAMERA master/assemble.py
    & $py tools/bl.py build CAMERA master/master.blend master/check.py -- --clearance

The ordinary assembly command accepts the current delivered files and fills selected gaps from GREY. The timing film uses separate stand-ins in seats/CAMERA/proxies.py. Those stand-ins are excluded from the master. Read build.json for exact inputs, missing files and remaining grey parts. The complete hero cup is in TABLE, so cup.blend is intentionally excluded. Lighting is applied once after append. The EV curve in camera.json is refreshed from power.exposure_curve().

For the final build, every expected seat file must be present.

    & $py tools/bl.py build CAMERA master/assemble.py -- --strict --sections all
    & $py tools/bl.py build CAMERA master/master.blend master/check.py -- --strict --clearance --dynamic

To repackage one or more sections of a frozen scene, read that same master without rebaking lamps or changing assets. The frame ranges and permitted omissions live in sections.json. The saved files keep the original frame numbers and full motion curves, including the frames immediately outside their ranges.

    & $py tools/bl.py build CAMERA master/master.blend master/assemble.py -- --from-master --sections A,B
    & $py tools/bl.py build CAMERA master/sec_A.blend master/check.py
    & $py master/seams.py --pairs AB --pct 50 --samples 16

For continuity, inspect the two frames on each side at the same film times from both packages. seams.py stores the RGB pair and a sixfold difference sheet under audit. The render cache uses each section's digest and render settings. The script reports numerical outliers for inspection. It does not decide whether a seam is visible.

The static clearance pass checks every camera position against dependency graph surfaces at a reference frame. Dynamic mode also updates nearby transform animation and evaluates meshes on those frames. The 0.51 m upper bound is intentional. A value of 0.51 means no nearer surface was found. Nonuniform scales use a conservative lower distance bound and are flagged. This test concerns camera clearance, not every object intersection in the scene. It does not test focus quality, whether the target is obscured, motion subjectivity or the look of the film.

master/lamps.json is the assembled lamp report for FOLEY and MIX. reports/lamps_<hash>.json preserves it by master identity. Other seats overwrite common/lamps.json in isolated look tests.

## Versioned builds

Keep every reviewed version in its own directory. Do not render the unsplit master. It exceeds the memory budget during Cycles synchronization. Supply review and final renders with the matching sec_*.blend.

    & $py tools/bl.py build CAMERA master/assemble.py -- --strict --lean --sections all --output master/v2
    & $py master/package_audit.py v2 --dynamic
    & $py master/publish.py v2

The package audit reopens every blend, verifies packed bytes and image dimensions, checks keyframes, and compares the embedded scene identity to its manifest. Use --preview only for intentionally incomplete inputs. The publish step creates hardlinks to the versioned files and replaces active links atomically one file at a time. build.json is committed last. Never publish over an active render. RENDER freezes its own copy and verifies hashes.

The --lean option preserves the full master and swaps only distant texture copies in the standalone sections. The report includes every removed object, crop and texture size. Reopen and verify those records after a new build. Litter at the mouth of the concourse remains visible through the B/C boundary. The cut at X=5.8 in C leaves clearance below the edge of the image through the three-frame handles.

## Review movie

Use these switches only for the director-reserved preview queue. Normal shared-GPU tests use a short budget. The reserved pass starts each section once, stops before the RAM or dedicated memory ceiling, then resumes at an unwritten frame.

    & $py seats/CAMERA/section_film.py v2 --parts ABCDEFGH --whole-section --finish --sound master/v2/preview_mix.wav
    & $py master/seams.py --folder master/v2 --reuse --preview seats/CAMERA/v1_pre.py --pct 30 --samples 16
    & $py seats/CAMERA/measured_motion.py seats/CAMERA/out/v2frames v2
    & $py seats/CAMERA/compare.py seats/CAMERA/out/v2frames v2

Three handles on either side of each section are included by default. The v1c preview used one handle, with two targeted corrections logged in master/v1c/preview_patches.json. It uses the base cache key and frozen mix_v3c. To verify the v1c cuts again without starting a render, run the following command.

    & $py master/seams.py --folder master/v1c --reuse --preview master/v1c/preview_base.py --pct 30 --samples 16 --handles 1

The movie join uses one image per frame. All handles are excluded from the movie itself. Review uses real lens focus, a three-bounce limit, 16 fixed samples at 576x324, and no motion blur. Production shutter, grade and full-resolution air are handled separately by RENDER and LIGHT.

## Frozen film and review

The sealed assembly is master/v2lock. A comes from v2ab, B and F from v2d, C from v2b, D and G from v2f, E and H from v2e. The full inspection master comes from v2e, with the original full-density escalator and wall. The active film uses eight independently approved sections. Its build manifest records the exact source and hash of each section. Use master/publish.py with the take name and --verify-only to compare every file with its sealed source and reopen audit. master/conform.py checks local camera channels across both three-frame handles. Only B has the eased reveal and new directory cue. The other cuts use the unchanged parts of the earlier curves.

The library scene is for inspection. A complete live rebuild from the artists' current files may differ from a reviewed package. Use a separate --output directory for a fresh build. Never save over a production package or its hardlinks.

The revision scripts preserve per-section provenance. targeted.py applies local changes to v2ab and v2c. final_keys.py aligns the full inspection scene's near-water keys with F. finish.py makes the authorized prop swaps. boundary.py restores the 847 escalator parts and the tiled wall for D and G. Each section has a matching JSON record. The source audit folder retains object-level changes, before and after fingerprints, and Blender's reopened file checks. The render driver uses seats/SHOPS/headless.py, required for C and D. At 01:28 the director authorized an additional D visibility key on load. SHOPS_ARCADE_dressing stays hidden through f0475 and becomes visible at f0476. The entire arcade and its reflection are outside the camera view when visibility changes. These are runtime adjustments, with no edits to the locked section files.

    & $py master/publish.py v2lock --verify-only
    & $py seats/CAMERA/section_film.py v2lock --pre seats/CAMERA/v2d_pre.py --handles 3 --pct 25 --samples 8 --budget 44 --parts GFEH --stop-eta 2026-12-30T04:50:00-06:00 --external-parts ABCD
    & $py seats/CAMERA/cutlist.py
    & $py seats/CAMERA/insert_finished.py v2lock --parts ABCD --complete
    & $py seats/CAMERA/preview.py v2 --dir seats/CAMERA/out/v2lockframes --film --sound sound/mix_v5.wav
    & $py seats/CAMERA/check_preview.py board/preview/v2.mp4
    & $py master/seams.py --reuse --folder master/v2lock --preview seats/CAMERA/v2d_pre.py --pct 25 --samples 8 --handles 3 --pairs EF,FG,GH
    & $py seats/CAMERA/overlap.py v2lock --pairs EF,FG,GH
    & $py farm/joins.py seats/CAMERA/out/v2lockframes board/preview/v2_joins --events master/v2lock/events.json
    & $py seats/CAMERA/residual.py v2lock seats/CAMERA/out/v2lockframes --out board/preview/v2_join
    & $py seats/CAMERA/spikes.py v2
    & $py seats/CAMERA/measured_motion.py seats/CAMERA/out/v2lockframes v2
    & $py seats/CAMERA/shutdown.py seats/CAMERA/out/v2lockframes v2
    & $py seats/LIGHT/flash.py seats/CAMERA/out/v2lockframes 1 1440
    & $py seats/CAMERA/insert_finished.py v2lock --parts ABCDEFGH --native-only --boundaries --complete

In the final check omit --boundaries to verify all 1,440 graded production PNGs against the sealed scene records and grading receipts, including approved corrections. This writes only the audit manifest. Repeat both change measurements, the peak list and the flash check on frames/final under the name final. The peak list validates the hash of events.json and requires 1,439 consecutive changes. It lists every flag and distinguishes exact cue starts, ends, nearby cues and fixture-level hit frames.

The review uses 480 by 270 images. The 01:29 stop on preview GPU work predates the 02:11 H lamp correction. The review H section retains the original output including a brightness jump on the cup at f1440. Production H requires the post-load script seats/LIGHT/out/h_zero.py (148d17a0132e) on every frame, with light tree off from f1345. Check its receipts and test the last 96 frames with seats/CAMERA/cup_audit.py frames/final final. A through D are downsampled graded production frames. E through H are 8-sample Cycles previews with no grade, grain, separately rendered air or motion blur. The preview render stopped after H on the director’s instruction. E/F, F/G and G/H each have six matched preview comparisons. The matched F/G test compares frames 862 through 867 around the original transition at 865. DECAY chose the F side through 867 at 01:34. The effective timeline in master/v2lock/audit/review_timeline.json and the corresponding frames/fg_override.json receipt move the transition to 868, with both the main and air passes from F for 865 through 867. All seven joins have three native production frames on each side. There are no new A–D preview GPU turns. For temporal changes, check every pair of adjacent film frames. These measure different effects.
