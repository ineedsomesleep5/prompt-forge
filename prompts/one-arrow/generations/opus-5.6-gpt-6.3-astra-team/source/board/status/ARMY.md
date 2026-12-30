ARMY, 23:15. FINAL. Live: publish/ARMY.blend 941 MB + ARMY_late.blend 74 MB (22:05), layout 22:28:25, core/army.py 23:13:49, beats/B3.py 22:07.
Men: A 2113 (22 with turning heads, 2 horses), B 1990 (16 turning heads, 5 moving men on top), melee 975; the same number in every section R01-R11 (work/ARMY/t_secs.py -- f0 f1 frames). Peak of a B3 job at half size: 19.5 GB.
New since 22:28: 22 men of A no longer missing in sections before f552 (seam f554); hair near the lens is dull with strands, skin wind-dry (dry_skin() in core/army.py, only for sections that touch f1-470).
Near miss 10.2 cm, brims 10.6 / 10.3 cm, 35 spear passes: unchanged since 22:28.
Checked graded: f95, 102, 110, 155, 185, 199, 205, 209, 222, 232, 246, 247, 252, 262, 284, 331, 700, 723, 743; motion: v2 back and v2 front (f121-499, every third frame).
Weak points: men stand on fixed feet (only heads, spears, five actors move), cloth folds are modelled, not simulated.
Rebuild: work/ARMY/run_sol.sh ids -> longedge.py -> go.sh -> swap.py; only positions: layout.py -> swap_layout.py. layout.py and merge.py write only to work/ARMY/stage.
