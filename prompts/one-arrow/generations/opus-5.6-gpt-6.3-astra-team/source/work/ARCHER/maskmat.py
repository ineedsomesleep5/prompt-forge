import sys; sys.path.insert(0, 'core'); from common import *
with bpy.data.libraries.load(P('publish/SAM_B_DRAW.blend'), link=True) as (a, b): b.collections = ['SAM_B_DRAW']
c = b.collections[0]
for o in c.all_objects:
    if o.get('part') == 'MASK' and o.type == 'MESH': print('M', o.name, len(o.data.vertices), [m.name for m in o.data.materials], [s.material.name if s.material else None for s in o.material_slots], [a.name for a in o.data.attributes][:14], [x.name for x in o.data.uv_layers])
m = next(o for o in c.all_objects if o.name == 'MASK_B_shell').material_slots[0].material; print('N mat', m.name, len(m.node_tree.nodes))
for n in m.node_tree.nodes:
    ins = [(i.name, (n2.from_node.name + '.' + n2.from_socket.name) if (n2 := (i.links[0] if i.is_linked else None)) else (round(i.default_value, 3) if isinstance(i.default_value, float) else [round(x, 3) for x in i.default_value] if hasattr(i.default_value, '__len__') and not isinstance(i.default_value, str) else i.default_value)) for i in n.inputs if hasattr(i, 'default_value') and (i.is_linked or n.type not in ('BSDF_PRINCIPLED',) or i.name in ('Roughness', 'Coat Weight', 'Coat Roughness', 'Base Color', 'Specular IOR Level'))]
    print('N', n.name, n.type, getattr(n, 'operation', '') or getattr(n, 'blend_type', ''), getattr(n, 'attribute_name', ''), ins)
