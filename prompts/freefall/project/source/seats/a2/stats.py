"""Summarise full-size test throughput and post-tonemap QC into the review folder."""
from pathlib import Path
import csv,sys,json
import numpy as np
D=Path(__file__).resolve().parent
REVIEW=D.parents[1]/'review/a2'
def read_csv(fn):
    with fn.open() as fp:
        return [{k:float(v) if v else float('nan') for k,v in r.items()} for r in csv.DictReader(fp)]
def main(name):
    p=D/'benchmark'/name
    meta=json.loads((p/'manifest.json').read_text())
    rows=read_csv(p/'timings.csv')
    motion=', '.join(str(v) for v in meta['motion'].values())
    prep=meta['build_seconds']
    peak=meta['peak_gpu_mib']
    lines=[f'# FREEFALL  |  A2  |  {name}', '',
           f"Blender {meta['blender']}, Cycles OptiX on RTX 5090. {meta['arguments'].get('res','1920x1080')} through master.assemble with all four builders present. O1’s shutter curve is active. Fixed seed 7, Blackman-Harris width 1.34, GPU OIDN HIGH with accurate albedo and normal input. Output is 16-bit RGB DWAA EXR. The PNGs use the common tonemap.",'',
           f"Motion cache  {motion}",'',
           '| Frames | Samples | Min | Threshold | Bounces | Shutter | f-stop | Mean s | Max s | Worst frame |',
           '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    series=[(275,286),(485,496),(565,576)]
    ranges=[(a,b) for a,b in series if sum(a<=int(r['frame'])<=b for r in rows)==12]
    extras=sorted(int(r['frame']) for r in rows if not any(a<=int(r['frame'])<=b for a,b in ranges))
    ranges=sorted(ranges+[(f,f) for f in extras])
    for a,b in ranges:
        r=[x for x in rows if a<=x['frame']<=b]
        if not r:continue
        worst=max(r,key=lambda x:x['total']);v=r[0]
        focal=np.mean([x.get('fstop',0) for x in r])
        frames=str(a) if a==b else f'{a}–{b}'
        lines.append(f"| {frames} | {int(v['samples'])} | {int(v['min'])} | {v['threshold']:.3f} | {int(v['bounces'])} | {v.get('shutter',.5):.2f} | {focal:.2f} | {np.mean([x['total'] for x in r]):.3f} | {worst['total']:.3f} | {int(worst['frame'])} |")
    sec=np.array([x['total'] for x in rows])
    lines.extend(['',f'{len(rows)} frames, {sec.mean():.3f} s/frame mean including the first cold render. Maximum {sec.max():.3f} s. Includes frame preparation, EXR write and atomic rename. A separate {prep:.2f} s scene build adds {prep/len(rows):.3f} s/frame, for a measured {(sec.sum()+prep)/len(rows):.3f} s/frame with assembly. Excludes queue wait, Blender launch, teardown and QC. GPU peak across the device {peak} MiB.','',
                 '## Temporal checks','',
                 '| Run | Mean luma | Hot % | Worst luma step | Detail gradient | Flat residual | Edge residual | Isolated whites / MP |',
                 '|---|---:|---:|---:|---:|---:|---:|---:|'])
    for a,b in series:
        q=REVIEW/(name+'_'+str(a)+'_stats.csv')
        if not q.exists():continue
        rows=read_csv(q)
        col=lambda k:np.array([r[k] for r in rows])
        avg=lambda k:np.nanmean(col(k))
        lines.append(f"| {a}–{b} | {avg('Y_mean'):.2f} | {avg('Y_hot_pct'):.2f} | {np.nanmax(col('dY')):.2f} | {avg('grad95'):.2f} | {avg('flat95'):.2f} | {avg('edge95'):.2f} | {avg('isolated_per_mp'):.2f} |")
    lines.extend(['','Luma is 8-bit display code after the common curve, hot above 235. Detail gradient is the 95th percentile of the Sobel gradient in the middle 60% of the frame. Flat and edge residuals are the average p95 absolute difference between each interior frame and the mean of its two neighbours, after DIS flow compensation and a 1.5 px round-trip rejection. Isolated whites exceed 229 with both adjacent 5 × 5 windows below 98 after the same warp, per megapixel. A real glint, moving reflection, change of focus, camera acceleration, defocus or failed correspondence can contribute. These counts cannot by themselves separate sparkle from noise. Inspect both the full-frame contact strips and native crops.','',
                  'The manifest, per-frame CSV, GPU log, linear EXRs and common-curve proofs are in seats/a2/benchmark/'+name+'. The contact strips, native detail sheets and per-frame QC CSVs are alongside this report.',''])
    text='\n'.join(lines)
    (REVIEW/(name+'_measurements.md')).write_text(text,encoding='utf-8')
    print(text)
if __name__=='__main__':main(sys.argv[1])

