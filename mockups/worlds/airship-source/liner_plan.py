# Run by liner.py (VIEW=plan): the main deck and the deck above it, cut open and seen from straight above, bow to the right. liner_names.py adds the names.
for o in bpy.data.objects:
    if o.name.split('.')[0] in('land','land2','beyond','col','Sphere') or o in WHO:o.hide_render=True
for o in UPPER:o.hide_render=True
S.render.film_transparent=True;S.view_settings.exposure=.15;so.rotation_euler=Vector((.35,.45,.8)).to_track_quat('Z','Y').to_euler();c.type='ORTHO';c.ortho_scale=86;S.render.resolution_x,S.render.resolution_y=2580,900;S.render.image_settings.color_mode='RGBA'
for n,cut in(('0',2.62),('1',5.3)):c.clip_start=80-cut;co.location=(0,-11.5,80);co.rotation_euler=(0,0,rad(90)*-1+pi);S.render.filepath='/tmp/bld/out/l_plan%s.png'%n;bpy.ops.render.render(write_still=True)
S.render.film_transparent=False;c.type='PERSP';c.clip_start=.05
