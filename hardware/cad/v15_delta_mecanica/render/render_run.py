import bpy
ns = {"__name__": "navi_blender"}
exec(open(r"C:\Users\hered\OneDrive\Escritorio\NAVI\hardware\cad\v15_delta_mecanica\render\navi_blender.py", encoding="utf-8").read(), ns)
ns["render_scenes"](40)
