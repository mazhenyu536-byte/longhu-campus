exec(open('rail.py',encoding='utf-8-sig').read())
setup(1920,5)
sun=next(o for o in S.objects if o.type=='LIGHT' and o.data.type=='SUN')
sun.rotation_euler=Vector((.60,.78,-.516)).to_track_quat('-Z','Y').to_euler()
sun.data.angle=.032;sun.data.energy=7.5;sun.data.color=(1.0,.741,.503)
S.view_settings.exposure=-.29
S.world.node_tree.nodes.get('Background').inputs[1].default_value=.217
for f in range(408,1152):render('color',f)
