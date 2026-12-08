# Makes a copy of lock/scene.py whose render engine comes from the ENG env var.
import io
src=io.open('lock/scene.py',encoding='utf-8').read()
old="S.render.engine='CYCLES'; S.cycles.samples=SMP; S.cycles.use_denoising=True"
assert old in src, "render line not found"
new='''ENG=os.environ.get("ENG","CYCLES")
if ENG=="CYCLES":
    S.render.engine='CYCLES'; S.cycles.samples=SMP; S.cycles.use_denoising=True
else:
    for name in ("BLENDER_EEVEE","BLENDER_EEVEE_NEXT"):
        try:
            S.render.engine=name; break
        except Exception as e: print("engine",name,"failed",e)
    print("ENGINE",S.render.engine)
    for k,v in (("taa_render_samples",32),("use_raytracing",True),("use_shadows",True),("use_gtao",True)):
        try: setattr(S.eevee,k,v)
        except Exception as e: print("eevee opt",k,"skipped")'''
io.open('lock/scene_t.py','w',encoding='utf-8').write(src.replace(old,new))
print("patched")
