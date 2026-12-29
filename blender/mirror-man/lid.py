import bpy,numpy as np
def lidfix(P,k=.85,col=None):
    """closed lids: the skin photo is dark and stretched there, so paint the lid with the skin colour right below the eye"""
    b=P['body']; me=b.data; kb=me.shape_keys.key_blocks; n=len(me.vertices)
    g=lambda s:(lambda a:(s.data.foreach_get('co',a),a.reshape(-1,3))[1])(np.zeros(n*3))
    B=g(kb['Basis']) if 'Basis' in kb else g(kb[0]); w=np.zeros(n)
    for s in('x_blinkL','x_blinkR'):
        d=np.linalg.norm(g(kb[s])-B,axis=1); w=np.maximum(w,np.clip((d/d.max()-.08)/.35,0,1))
    e=np.zeros(len(me.edges)*2,int); me.edges.foreach_get('vertices',e); e=e.reshape(-1,2)
    a=me.attributes.get('lid') or me.attributes.new('lid','FLOAT','POINT'); a.data.foreach_set('value',w.astype(np.float32))
    print('LID',(w>.5).sum())
    for sl in b.material_slots:
        m=sl.material
        if not m or not m.node_tree: continue
        nt=m.node_tree; p=next((x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'),None)
        if not p or not p.inputs['Base Color'].links: print('skip',m.name); continue
        l=p.inputs['Base Color'].links[0]; src=l.from_socket
        at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='lid'; mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'
        mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=k; nt.links.new(at.outputs['Fac'],mu.inputs[0]); nt.links.new(mu.outputs[0],mx.inputs[0])
        nt.links.new(src,mx.inputs[6]); mx.inputs[7].default_value=(*(col or (.50,.27,.18)),1); nt.links.new(mx.outputs[2],p.inputs['Base Color'])
        print('LIDMAT',m.name,src.node.type)
