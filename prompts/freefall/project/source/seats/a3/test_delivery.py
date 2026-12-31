"""A moving FFmpeg test pattern exercises the complete encode/decode path before final plates arrive.
The test cannot publish. It writes only under seats/a3/test/codec.
"""
from encode_and_check import *
from types import SimpleNamespace
from unittest.mock import patch

def main():
    d=HERE/'test/codec'
    d.mkdir(exist_ok=True)
    temp=d/'pattern.mp4'
    a=SimpleNamespace(src=d,audio=MIX,preset='veryfast',crf=14.5)
    runner=subprocess.run
    def fixture(cmd,**kw):
        # Only the test input is substituted. All color, muxing and time options are production's.
        start=cmd.index('-framerate')
        end=cmd.index(str(d/'%04d.png'))+1
        cmd[start:end]=['-f','lavfi','-i','testsrc2=size=1920x1080:rate=24:duration=30,format=rgb24']
        return runner(cmd,**kw)
    with patch('subprocess.run',side_effect=fixture):encode(a,temp)
    verify(temp,d,None,MIX)
if __name__=='__main__':main()