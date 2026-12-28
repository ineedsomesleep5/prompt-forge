import PyOpenColorIO as o, numpy as np
c = o.Config.CreateFromFile(r"D:\Blender\blender-5.2.0-windows-x64\5.2\datafiles\colormanagement\config.ocio"); t = o.DisplayViewTransform(src="Linear Rec.709", display="sRGB", view="AgX"); g = o.GroupTransform(); l = o.LookTransform();
v = o.LegacyViewingPipeline(); v.setDisplayViewTransform(t); v.setLooksOverrideEnabled(True); v.setLooksOverride("AgX - Medium High Contrast"); p = v.getProcessor(c, c.getCurrentContext()).getDefaultCPUProcessor()
n = 49; x = 2.**np.linspace(-11, 6, n); x[0] = 0; R, G, B = np.meshgrid(x, x, x, indexing="ij"); a = np.stack([R, G, B], -1).reshape(-1, 3).astype(np.float32).copy(); p.applyRGB(a); np.save(r"work\agx.npy", a.reshape(n, n, n, 3)); print(a.min(), a.max())
