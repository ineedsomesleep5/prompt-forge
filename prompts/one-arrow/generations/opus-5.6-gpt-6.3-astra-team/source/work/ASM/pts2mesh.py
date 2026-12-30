"""point clouds made by 'Mesh to Points' (B3_dust, B3_slide) -> the same grains as little round meshes. A point cloud beside THICK_LINEAR hair makes every ray of the card 5 times slower."""
import bpy
def convert():
    n = 0
    for g in bpy.data.node_groups:
        if g.type != "GEOMETRY": continue
        for m in [x for x in g.nodes if x.type == "MESH_TO_POINTS"]:
            N, L = g.nodes, g.links; src = m.inputs["Mesh"].links[0].from_socket; rad = m.inputs["Radius"]; out = [l.to_socket for l in m.outputs[0].links]
            ico = N.new("GeometryNodeMeshIcoSphere"); ico.inputs["Radius"].default_value = 1.; ico.inputs["Subdivisions"].default_value = 2
            sm = N.new("GeometryNodeSetShadeSmooth"); L.new(ico.outputs["Mesh"], next(i for i in sm.inputs if i.type == "GEOMETRY"))
            ip = N.new("GeometryNodeInstanceOnPoints"); L.new(src, ip.inputs["Points"]); L.new(sm.outputs[0], ip.inputs["Instance"]); sc = N.new("ShaderNodeCombineXYZ")
            for i in range(3):
                if rad.links: L.new(rad.links[0].from_socket, sc.inputs[i])
                else: sc.inputs[i].default_value = rad.default_value
            L.new(sc.outputs[0], ip.inputs["Scale"]); re = N.new("GeometryNodeRealizeInstances"); L.new(ip.outputs[0], re.inputs[0])
            for o in out: L.new(re.outputs[0], o)
            N.remove(m); n += 1; print("PTS2MESH", g.name, flush=True)
    return n
