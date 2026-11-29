import adsk.core, adsk.fusion, os, traceback

RAIZ = r"C:\Users\hered\OneDrive\Escritorio\NAVI"
PUNTOS = [(-28.0, 70.0), (28.0, 70.0), (0.0, 113.0)]
R_ISLA, R_POSTE, R_AGUJERO = 3.5, 2.4, 0.85
Z_TAPA, Z_PLACA, Z_FONDO = 4.0, 5.5, 1.0
LOG = os.path.join(RAIZ, "tools", "fusion", "postes_tapa_log.txt")

def mm(v):
    return v / 10.0

def plano(c, z):
    if z == 0:
        return c.xYConstructionPlane
    i = c.constructionPlanes.createInput()
    i.setByOffset(c.xYConstructionPlane, adsk.core.ValueInput.createByReal(mm(z)))
    return c.constructionPlanes.add(i)

def circulos(c, pl, r, nombre):
    sk = c.sketches.add(pl)
    sk.name = nombre
    for x, y in PUNTOS:
        sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(mm(x), mm(y), 0), mm(r))
    perfiles = adsk.core.ObjectCollection.create()
    for i in range(sk.profiles.count):
        perfiles.add(sk.profiles.item(i))
    return sk, perfiles

def extruir(c, perfiles, dist, op, cuerpo, negativo=False):
    ei = c.features.extrudeFeatures.createInput(perfiles, op)
    ext = adsk.fusion.DistanceExtentDefinition.create(adsk.core.ValueInput.createByReal(mm(dist)))
    ei.setOneSideExtent(ext, adsk.fusion.ExtentDirections.NegativeExtentDirection if negativo else adsk.fusion.ExtentDirections.PositiveExtentDirection)
    ei.participantBodies = [cuerpo]
    return c.features.extrudeFeatures.add(ei)

salida = []
try:
    app = adsk.core.Application.get()
    d = adsk.fusion.Design.cast(app.activeProduct)
    occ = [o for o in d.rootComponent.allOccurrences if o.component.name.lower().startswith("tapa trasera")][0]
    c = occ.component
    cuerpo = max([c.bRepBodies.item(i) for i in range(c.bRepBodies.count)], key=lambda b: b.volume)
    v0 = cuerpo.volume
    salida.append("componente " + c.name + " cuerpo " + cuerpo.name + " volumen0 " + str(round(v0, 3)))
    sk, p = circulos(c, plano(c, 0), R_ISLA, "Postes M2 isla")
    extruir(c, p, Z_TAPA, adsk.fusion.FeatureOperations.JoinFeatureOperation, cuerpo)
    sk, p = circulos(c, plano(c, Z_TAPA), R_POSTE, "Postes M2 poste")
    extruir(c, p, Z_PLACA - Z_TAPA, adsk.fusion.FeatureOperations.JoinFeatureOperation, cuerpo)
    sk, p = circulos(c, plano(c, Z_PLACA), R_AGUJERO, "Postes M2 agujero")
    extruir(c, p, Z_PLACA - Z_FONDO, adsk.fusion.FeatureOperations.CutFeatureOperation, cuerpo, True)
    cuerpo = max([c.bRepBodies.item(i) for i in range(c.bRepBodies.count)], key=lambda b: b.volume)
    bb = cuerpo.boundingBox
    salida.append("volumen1 " + str(round(cuerpo.volume, 3)) + " zmax " + str(round(bb.maxPoint.z * 10, 3)) + " cuerpos " + str(c.bRepBodies.count))
    destino = os.path.join(RAIZ, "hardware", "cad", "v5_delta_pro_plus", "tapa_trasera_panal.stl")
    em = d.exportManager
    o = em.createSTLExportOptions(cuerpo, destino)
    o.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    em.execute(o)
    salida.append("stl " + destino)
    salida.append("OK")
except Exception:
    salida.append(traceback.format_exc())
open(LOG, "w").write("\n".join(salida))
print("\n".join(salida))
