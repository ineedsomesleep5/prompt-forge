"""Run with tools/q.py run. Stages the full print and verifies it before publishing."""
import sys
sys.dont_write_bytecode=True
import csv, argparse, subprocess, shutil, json
from edit import (OUT,ROOT,STAGE,RATE,EV,STEMS,sf,used,log,filterband,mix,reflections,
                  linked_print,peak)
from pathlib import Path
import scenes

def credits():
    rows=["# ONE ARROW / recorded sound","",
          "The local MP3s are the public HQ previews from [Freesound](https://freesound.org/). "
          "Each has a JSON receipt with a SHA-256 checksum. All recordings carry the "
          "[CC0 1.0 dedication](https://creativecommons.org/publicdomain/zero/1.0/).",
          "","| Folder | File | Source recording | Recordist | Licence | Use |","|---|---|---|---|---|---|"]
    for root in (ROOT,ROOT/"strike"):
        folder=root/"assets"/"SOUND"
        for p in sorted(folder.glob("*.json")):
            if root!=ROOT and p.stem not in used: continue
            row=json.loads(p.read_text(encoding="utf8"))
            title=row["title"].rsplit(" by ",1)[0].replace("|","/")
            status="Mix" if p.stem in used else "Audition only"
            rows.append(f"| {folder.relative_to(ROOT).as_posix()} | [{p.stem}.mp3]({row['source']}) | "
                        f"[{title}]({row['url']}) | {row['author']} | {row['license']} | {status} |")
    (STAGE/"CREDITS_SOUND.md").write_text("\n".join(rows)+"\n",encoding="utf8")
def safe_copy(src,dst):
    tmp=STAGE/("incoming_"+dst.name)
    shutil.copyfile(src,tmp)
    tmp.replace(dst)
def build():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--publish",action="store_true",help="Replace the production sound files after passing QC")
    ap.add_argument("--preview",type=str,help="Mux a local picture-only MP4 with the new print")
    ap.add_argument("--passes",type=Path,help="Read a camera-matched spear list in place of the current ARMY layout")
    args=ap.parse_args()
    if args.passes:
        args.passes=args.passes.resolve()
        assert args.passes.is_relative_to(ROOT)
    passes=scenes.spear_data(args.passes)
    scenes.design(passes)
    print(len(log),"events from",len(used),"recordings",flush=True)
    reflections()
    prints=linked_print(mix)
    for k,x in prints.items():
        sf.write(STAGE/f"one_arrow_{k}.wav",x,RATE,subtype="PCM_24")
    phone=filterband(prints["mix"].mean(1),285,5300,4)
    assert peak(phone)<1
    sf.write(STAGE/"phone.wav",phone,RATE,subtype="PCM_24")
    with (STAGE/"edit.csv").open("w",encoding="utf8",newline="") as file:
        w=csv.writer(file)
        w.writerow(["start_frame","end_frame_exclusive","source","stem","level_before_master","reference","dry_attack_frame","dry_peak_frame"])
        w.writerows(sorted(log))
    (STAGE/"passes.json").write_text(json.dumps(passes,indent=1),encoding="utf-8")
    credits()
    subprocess.run([sys.executable,str(OUT/"qc.py"),"--stage"],cwd=ROOT,check=True)
    files=[f"one_arrow_{k}.wav" for k in (*STEMS,"mix")]+["QC.md","edit.csv","passes.json"]
    if args.preview:
        subprocess.run([sys.executable,str(OUT/"mux.py"),args.preview,"--stage"],cwd=ROOT,check=True)
        files.extend(["preview_v1.mp4","preview_QC.md"])
    if args.publish:
        for k in files: safe_copy(STAGE/k,OUT/k)
        safe_copy(STAGE/"CREDITS_SOUND.md",ROOT/"assets"/"CREDITS_SOUND.md")
        print("Published",len(files),"files and the source register")
    else:
        print("Draft in",STAGE.relative_to(ROOT))
if __name__=="__main__": build()
