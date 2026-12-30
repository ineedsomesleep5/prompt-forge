"""Post-build integrity and notification of stale delivery inputs."""
from mix import *

def status():
    current=readjson(QC/'last_build.json')
    name=current['version']
    path=SOUND/('mix_'+name+'.wav')
    present=inputs()
    changed=[item for item,h in current['sources'].items() if present.get(item)!=h]
    assembly=ROOT/current.get('assembly','master')
    build=readjson(assembly/'build.json') if (assembly/'build.json').is_file() else {}
    disagreements=[k for k,h in current['sources'].items() if k!='foley.json' and build.get('shared',{}).get(k)!=h]
    lamp=assembly/'lamps.json'
    fixtures=ROOT/'seats'/'FOLEY'/'checks'/'lamp_source.json'
    light_source=readjson(fixtures) if fixtures.is_file() else {}
    lamps_match=lamp.is_file() and sha(lamp)==current.get('master_lamp_report')==light_source.get('sha256')
    geometry=QC/'geometry.json'
    close=geometry.is_file() and sha(geometry)==current.get('geometry_hash') and readjson(geometry).get('build')==build.get('built')
    dry=[k for k,h in current['effects']['dry_files'].items() if not (SOUND/'dry'/k).exists() or sha(SOUND/'dry'/k)!=h]
    led={r[0] for r in csv.reader((SOUND/'LEDGER.csv').open(encoding='utf-8-sig'))}
    files={p.relative_to(SOUND).as_posix() for p in SOUND.rglob('*') if p.suffix.lower() in ('.wav','.m4a','.flac','.ogg','.aif','.mp3')}
    checksum=current['print_sha256']
    ok=(sha(path)==checksum)
    final=SOUND/'final_mix.wav'
    final_match=final.exists() and sha(final)==checksum
    report=QC/(name+'_aac.json')
    decoded=readjson(report) if report.exists() else None
    level=decoded['decoded']['input_tp'] if decoded and decoded['source_sha']==checksum else None
    actual=QC/'production_avsync.json'
    media_ok=None
    if actual.is_file():
        film=readjson(actual)
        if film.get('source_sha')==checksum:
            media=ROOT/film['media']
            media.resolve().relative_to(ROOT.resolve())
            media_ok=media.exists() and sha(media)==film['media_sha']
            if media_ok:level=film['profile']['estimated_dbtp']
    out=dict(latest=name,print_matches=ok,published=final_match,changed_metadata=changed,changed_sources=dry,
        picture_assembly=current.get('assembly','master'),picture_input_mismatch=disagreements,
        lamp_files_match=lamps_match,geometry_matches=close,
        program_current=fingerprint()==current['program_input'],missing_ledger=sorted(files-led),audio_count=len(files),
        decoded_dbtp=level,production_media_matches=media_ok,limiter_reduction=current['master']['max_reduction_db'],
        missing=current['effects']['missing_events'],source_disagreements=current['effects']['manifest_changes'])
    return out
if __name__=='__main__':
    item=status()
    writejson(QC/'revision.json',item)
    print(json.dumps(item,indent=1))
