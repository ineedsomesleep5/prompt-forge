"""Front cabinet boot timing seen through CAMERA v1.7. Full-resolution source, 24 adjacent frames per strip."""
import motion_audit as m
m.SOURCE=m.HERE/'tests/front17'
for name,start in (('cabinet_a',509),('cabinet_b',513)):
    m.strip(name,start,[.103,.607],392,183,n=24,cols=4,scale=.75)
