# Run by liner.py (VIEW=plan): the main deck and the deck above it, cut open and seen from straight above, bow to the right. liner_names.py adds the names.
for o in bpy.data.objects:
    if o.name.split('.')[0] in('land','land2','beyond','col','Sphere') or o in WHO:o.hide_render=True
showextra('plan')
for o in UPPER:o.hide_render=True
S.render.film_transparent=True;S.view_settings.exposure=.15;so.rotation_euler=Vector((.35,.45,.8)).to_track_quat('Z','Y').to_euler();c.type='ORTHO';c.ortho_scale=86;S.render.resolution_x,S.render.resolution_y=2580,900;S.render.image_settings.color_mode='RGBA'
for n,cut in() if os.environ.get('SIDE') else(('0',2.45),('1',5.0)):c.clip_start=80-cut;co.location=(0,-11.5,80);co.rotation_euler=(0,0,rad(90)*-1+pi);S.render.filepath='/tmp/bld/out/l_plan%s.png'%n;bpy.ops.render.render(write_still=True)
S.render.film_transparent=False;c.type='PERSP';c.clip_start=.05

# the whole ship from the starboard side, with the optional places in
for o in UPPER:o.hide_render=False
showextra('outx')
for o in WHO:o.hide_render=True
S.render.film_transparent=True;c.type='ORTHO';c.ortho_scale=222;S.render.resolution_x,S.render.resolution_y=2580,680;so.rotation_euler=Vector((.75,.35,.62)).to_track_quat('Z','Y').to_euler();co.location=(150,-52,9.5);co.rotation_euler=(rad(90),0,rad(90));S.render.filepath='/tmp/bld/out/l_plan2.png';bpy.ops.render.render(write_still=True);S.render.film_transparent=False;c.type='PERSP'
