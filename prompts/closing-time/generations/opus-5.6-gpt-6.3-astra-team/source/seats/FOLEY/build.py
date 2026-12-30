"""Rebuild the dry library and ledger, then bind to CAMERA's sole source of timing."""
import time,sys
from refs import ledger
import electrical, details, machines, booth, fixtures, close_detail, store_detail
def build():
    jobs=[electrical.clock,electrical.electrical,electrical.hum,electrical.screens, details.water, details.rustle, details.vents, details.servo, details.fan, close_detail.close_detail, close_detail.settle, store_detail.store_detail, machines.escalator, machines.arcade, machines.rocker, booth.booth, fixtures.fixtures]
    opts=sys.argv[1:]
    for fn in jobs:
        if opts and fn.__name__ not in opts:continue
        start=time.time()
        try:fn()
        finally:ledger()
        print(fn.__name__,'ok %.1fs'%(time.time()-start),flush=True)
if __name__=='__main__':
    build()
    if len(sys.argv)==1:
        from place import main
        main()
        ledger()
