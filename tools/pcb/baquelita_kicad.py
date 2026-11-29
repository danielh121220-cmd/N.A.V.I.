import json
import os
import sys
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arte_placa as A
import baquelita_placa as P
import baquelita_salidas as S

NOMBRE = S.NOMBRE
OX, OY = 100.0, 200.0


def U():
    return str(uuid.uuid4())


def K(x, y):
    return (round(OX + x, 4), round(OY - y, 4))


def xy(pts):
    return " ".join(f"(xy {K(x, y)[0]:.4f} {K(x, y)[1]:.4f})" for x, y in pts)


def limpio(t):
    return t.replace("Ω", "").replace("·", "-").replace("í", "i").replace("Í", "I").replace('"', "")


def redes(lista):
    ns = [""]
    for pz in lista:
        for pd in pz["pads"]:
            if pd["net"] and pd["net"] not in ns:
                ns.append(pd["net"])
    return ns


def huella(pz, NID):
    xs = [p["x"] for p in pz["pads"]]; ys = [p["y"] for p in pz["pads"]]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    ax, ay = K(cx, cy)
    nombre = {"esp32": "NAVI:ESP32_DevKit_V1_30p_W25.4", "res": "NAVI:R_Axial_P10.16mm_baquelita"}.get(pz["tipo"])
    if pz["tipo"] == "tira":
        dx, dy = pz["paso"]
        nombre = f"NAVI:Tira_1x{len(pz['pads']):02d}_P2.54mm_{'H' if dy == 0 else 'V'}_baquelita"
    s = [f'(footprint "{nombre}" (layer "F.Cu") (uuid "{U()}") (at {ax:.4f} {ay:.4f} 0)',
         f'(property "Reference" "{pz["ref"]}" (at 0 0 0) (layer "F.SilkS") hide (uuid "{U()}") (effects (font (size 1 1) (thickness 0.15))))',
         f'(property "Value" "{limpio(pz["valor"])}" (at 0 0 0) (layer "F.Fab") (uuid "{U()}") (effects (font (size 0.9 0.9) (thickness 0.12))))',
         "(attr through_hole)"]
    for pd in pz["pads"]:
        X, Y = K(pd["x"], pd["y"])
        rx, ry = X - ax, Y - ay
        f = pd["forma"]
        if f == "oval_v":
            forma, tam = "oval", "1.8 2.8"
        elif f == "oval_h":
            forma, tam = "oval", "2.8 1.8"
        else:
            forma, tam = "circle", "2.3 2.3"
        net = f' (net {NID[pd["net"]]} "{pd["net"]}")' if pd["net"] else ""
        s.append(f'(pad "{pd["num"]}" thru_hole {forma} (at {rx:.4f} {ry:.4f}) (size {tam}) (drill {pd["taladro"]}) (layers "*.Cu" "B.Mask"){net} (pinfunction "{limpio(str(pd["nombre"]))}") (uuid "{U()}"))')
    s.append(")")
    return "\n  ".join(s)


def agujero(x, y):
    X, Y = K(x, y)
    return (f'(footprint "NAVI:Agujero_M2_baquelita" (layer "F.Cu") (uuid "{U()}") (at {X:.4f} {Y:.4f} 0)\n'
            f'  (property "Reference" "H" (at 0 -3 0) (layer "F.SilkS") hide (uuid "{U()}") (effects (font (size 1 1) (thickness 0.15))))\n'
            f'  (property "Value" "M2" (at 0 3 0) (layer "F.Fab") (uuid "{U()}") (effects (font (size 1 1) (thickness 0.15))))\n'
            f'  (attr exclude_from_pos_files exclude_from_bom)\n'
            f'  (pad "" np_thru_hole circle (at 0 0) (size {P.DIAM_AGUJERO} {P.DIAM_AGUJERO}) (drill {P.DIAM_AGUJERO}) (layers "*.Cu" "*.Mask") (uuid "{U()}"))\n)')


def poligonos(g, capa, relleno=True, ancho=0.0):
    out = []
    for anillo in A.piezas_simples(g):
        out.append(f'(gr_poly (pts {xy(anillo)}) (stroke (width {ancho}) (type solid)) (fill {"solid" if relleno else "none"}) (layer "{capa}") (uuid "{U()}"))')
    return out


def pcb(lista, rs, contorno):
    NETS = redes(lista)
    NID = {n: i for i, n in enumerate(NETS)}
    s = ['(kicad_pcb (version 20240108) (generator "navi_generador") (generator_version "8.0")',
         '(general (thickness 1.6) (legacy_teardrops no))', '(paper "A4")',
         '(title_block (title "N.A.V.I - Placa del lector v1.5 (baquelita 1 cara)") (date "2026-11-23") (rev "1.0") (company "Equipo N.A.V.I - Colegio Fiscomisional Salesiano Domingo Comin"))',
         '(layers (0 "F.Cu" signal) (31 "B.Cu" signal) (34 "B.Paste" user) (35 "F.Paste" user) (36 "B.SilkS" user "B.Silkscreen") (37 "F.SilkS" user "F.Silkscreen") (38 "B.Mask" user) (39 "F.Mask" user) (40 "Dwgs.User" user "User.Drawings") (41 "Cmts.User" user "User.Comments") (44 "Edge.Cuts" user) (45 "Margin" user) (46 "B.CrtYd" user "B.Courtyard") (47 "F.CrtYd" user "F.Courtyard") (48 "B.Fab" user) (49 "F.Fab" user))',
         '(setup (pad_to_mask_clearance 0) (allow_soldermask_bridges_in_footprints no) (pcbplotparams (layerselection 0x00010fc_ffffffff) (plot_on_all_layers_selection 0x0000000_00000000) (outputformat 1) (mirror yes) (outputdirectory "gerber/")))']
    for i, n in enumerate(NETS):
        s.append(f'(net {i} "{n}")')
    for pz in lista:
        s.append(huella(pz, NID))
    for x, y in P.AGUJEROS:
        s.append(agujero(x, y))
    for net, pts in rs:
        w = P.ancho(net)
        for a, b in zip(pts[:-1], pts[1:]):
            A1, B1 = K(*a), K(*b)
            s.append(f'(segment (start {A1[0]:.4f} {A1[1]:.4f}) (end {B1[0]:.4f} {B1[1]:.4f}) (width {w}) (layer "B.Cu") (net {NID[net]}) (uuid "{U()}"))')
    s.append(f'(gr_poly (pts {xy(list(contorno.exterior.coords)[:-1])}) (stroke (width 0.1) (type solid)) (fill none) (layer "Edge.Cuts") (uuid "{U()}"))')
    zona = list(contorno.buffer(-1.0).simplify(0.05).exterior.coords)[:-1]
    s.append(f'(zone (net {NID["GND"]}) (net_name "GND") (layer "B.Cu") (uuid "{U()}") (name "GND") (hatch edge 0.5) (connect_pads (clearance {P.CLR_RELLENO})) (min_thickness 0.5) (filled_areas_thickness no) (fill yes (thermal_gap 0.6) (thermal_bridge_width 0.9) (island_removal_mode 1) (island_area_min 3)) (polygon (pts {xy(zona)})))')
    b = P.ANTENA.bounds
    ant = [(b[0], b[1]), (b[2], b[1]), (b[2], b[3]), (b[0], b[3])]
    s.append(f'(zone (net 0) (net_name "") (layer "B.Cu") (uuid "{U()}") (name "ANTENA") (hatch edge 0.5) (connect_pads (clearance 0)) (min_thickness 0.25) (filled_areas_thickness no) (keepout (tracks allowed) (vias not_allowed) (pads allowed) (copperpour not_allowed) (footprints allowed)) (fill (thermal_gap 0.5) (thermal_bridge_width 0.5)) (polygon (pts {xy(ant)})))')
    s += poligonos(S.arte_cobre(), "B.Cu")
    lineas, polys, txt = S.serigrafia(lista, contorno)
    for l in lineas:
        for a, c in zip(l[:-1], l[1:]):
            A1, C1 = K(*a), K(*c)
            s.append(f'(gr_line (start {A1[0]:.4f} {A1[1]:.4f}) (end {C1[0]:.4f} {C1[1]:.4f}) (stroke (width 0.2) (type solid)) (layer "F.SilkS") (uuid "{U()}"))')
    for g in polys:
        s += poligonos(g, "F.SilkS")
    for t, x, y, alto, giro in txt:
        X, Y = K(x, y)
        s.append(f'(gr_text "{limpio(t)}" (at {X:.4f} {Y:.4f} {giro}) (layer "F.SilkS") (uuid "{U()}") (effects (font (size {alto} {alto}) (thickness {max(0.12, alto * 0.15):.3f}))))')
    X, Y = K(0, 4.0)
    s.append(f'(gr_text "Imprimir B.Cu en ESPEJO y NEGATIVO para el laser" (at {X:.4f} {Y:.4f} 0) (layer "Cmts.User") (uuid "{U()}") (effects (font (size 1.5 1.5) (thickness 0.2))))')
    s.append(")")
    return "\n".join(s)


def proyecto():
    clases = [{"name": "Default", "clearance": P.CLR, "track_width": P.W_SEN, "via_diameter": 2.0, "via_drill": 0.9,
               "microvia_diameter": 0.3, "microvia_drill": 0.1, "diff_pair_gap": 0.25, "diff_pair_via_gap": 0.25,
               "diff_pair_width": 0.2, "line_style": 0, "pcb_color": "rgba(0, 0, 0, 0.000)", "schematic_color": "rgba(0, 0, 0, 0.000)",
               "wire_width": 6, "bus_width": 12, "priority": 2147483647},
              {"name": "Potencia", "clearance": P.CLR, "track_width": P.W_POT, "via_diameter": 2.0, "via_drill": 0.9,
               "microvia_diameter": 0.3, "microvia_drill": 0.1, "diff_pair_gap": 0.25, "diff_pair_via_gap": 0.25,
               "diff_pair_width": 0.2, "line_style": 0, "pcb_color": "rgba(0, 0, 0, 0.000)", "schematic_color": "rgba(0, 0, 0, 0.000)",
               "wire_width": 6, "bus_width": 12, "priority": 0}]
    return json.dumps({"board": {"design_settings": {"rules": {"min_clearance": P.CLR, "min_track_width": P.W_SEN, "min_via_diameter": 2.0,
                                                                "min_through_hole_diameter": 0.8, "min_copper_edge_clearance": P.BORDE_CLR}}},
                       "meta": {"filename": f"{NOMBRE}.kicad_pro", "version": 1},
                       "net_settings": {"classes": clases, "meta": {"version": 3},
                                        "netclass_patterns": [{"netclass": "Potencia", "pattern": n} for n in P.POTENCIA]},
                       "schematic": {"legacy_lib_dir": "", "legacy_lib_list": []},
                       "sheets": [], "text_variables": {}}, indent=2)


def main(salida):
    os.makedirs(salida, exist_ok=True)
    lista = P.piezas(); rs = P.rutas(); c = P.borde()
    open(os.path.join(salida, f"{NOMBRE}.kicad_pcb"), "w", encoding="utf-8").write(pcb(lista, rs, c))
    open(os.path.join(salida, f"{NOMBRE}.kicad_pro"), "w", encoding="utf-8").write(proyecto())


if __name__ == "__main__":
    main(sys.argv[1])
