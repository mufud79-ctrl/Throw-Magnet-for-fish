"""Tapping-simulator style pet kit (headless Blender / bpy module).

Style: chunky smooth "plastic" shapes, oversized head (about 60% of the height), tiny stub limbs,
glossy black oval eyes with white glints, blush cheeks, flat saturated colours from a palette.
Every part is a primitive (ellipsoid, cone, tube, torus, crystal) whose UVs point at one cell of a
small palette texture, so the whole pet is one MeshPart + one texture in Roblox.
Parts with glow=True go to a separate <Name>_Glow mesh (set it to Neon in Roblox).

Units: 1 Blender unit = 1 stud. The pet faces -Y in Blender (towards the front view camera).
"""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix, Euler

V = lambda x, y, z: Vector((x, y, z))
CELLS = 8              # palette grid (8x8 cells) in the bottom-left quarter of the atlas
TEX = 1024             # atlas: palette cells (0..0.25) + painted face decal (0.25..1 square)
PAL = 0.25
FACE = (0.25, 0.25, 1.0, 1.0)


def on_ell(c, r, d):
    """Point on ellipsoid (centre c, radii r) along direction d, plus the surface normal there."""
    d = Vector(d).normalized()
    t = 1.0 / math.sqrt(sum((d[i] / r[i]) ** 2 for i in range(3)))
    p = Vector(c) + d * t
    n = Vector(((p - Vector(c))[i] / r[i] ** 2 for i in range(3))).normalized()
    return p, n


def face(n, up=V(0, 0, 1)):
    """Rotation (4x4) whose local +Z points along n."""
    return n.to_track_quat("Z", "Y").to_matrix().to_4x4()


class Pet:
    def __init__(self, name, rarity, glow_rgb=(0.3, 0.95, 1.0)):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.name, self.rarity, self.glow_rgb = name, rarity, glow_rgb
        self.colors, self.parts = [], []
        root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        self.out = os.path.join(root, "models", "Pets", rarity, name)
        os.makedirs(os.path.join(self.out, "previews"), exist_ok=True)

    # ------------------------------------------------------------------ parts
    def _cell(self, rgb):
        rgb = tuple(round(x, 3) for x in rgb)
        if rgb not in self.colors: self.colors.append(rgb)
        i = self.colors.index(rgb)
        return PAL * ((i % CELLS) + 0.5) / CELLS, PAL * ((i // CELLS) + 0.5) / CELLS

    def _add(self, name, bm, M, rgb, glow):
        bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        uv = me.uv_layers.new(name="UVMap"); u, v = self._cell(rgb)
        uv.data.foreach_set("uv", [u, v] * len(uv.data))
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
        self.parts.append((ob, glow))
        return ob

    def ell(self, name, c, r, rgb, rot=(0, 0, 0), R=None, glow=False, seg=24, ring=12):
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=1.0)
        Rm = R if R is not None else Euler(rot).to_matrix().to_4x4()
        return self._add(name, bm, Matrix.Translation(c) @ Rm @ Matrix.Diagonal((*r, 1)), rgb, glow)

    def rbox(self, name, c, size, rgb, e=0.3, rot=(0, 0, 0), glow=False, seg=40, ring=20):
        """Rounded cube (superellipsoid). size = full dimensions; smaller e = sharper corners."""
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=1.0)
        for v in bm.verts:
            v.co = Vector([math.copysign(abs(x) ** e, x) for x in v.co])
        M = Matrix.Translation(c) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((size[0] / 2, size[1] / 2, size[2] / 2, 1))
        return self._add(name, bm, M, rgb, glow)

    def face_patch(self, name, c, size, e, img, frac=0.88, n=48, lift=0.006):
        """Painted face decal: a grid that hugs the front (-Y) side of a rounded cube rbox(c, size, e)."""
        import numpy as np
        a, b, cc = size[0] / 2, size[1] / 2, size[2] / 2; p = 2.0 / e
        self.face_img = img
        bm = bmesh.new(); vs = []; uvs = []
        for j in range(n + 1):
            row = []
            for i in range(n + 1):
                u, v = i / n, j / n                   # v = 0 at the top
                x = (u * 2 - 1) * a * frac; z = (1 - v * 2) * cc * frac
                r = 1 - abs(x / a) ** p - abs(z / cc) ** p
                y = -b * max(r, 0) ** (1 / p) - lift
                row.append(bm.verts.new(Vector(c) + V(x, y, z)))
            vs.append(row)
        uvl = bm.loops.layers.uv.new("UVMap")
        u0, v0, u1, v1 = FACE
        for j in range(n):
            for i in range(n):
                f = bm.faces.new((vs[j][i], vs[j + 1][i], vs[j + 1][i + 1], vs[j][i + 1]))
                for lp, (ii, jj) in zip(f.loops, ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))):
                    lp[uvl].uv = (u0 + (u1 - u0) * ii / n, v1 - (v1 - v0) * jj / n)
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
        self.parts.append((ob, False))
        return ob

    def ell_on(self, name, host_c, host_r, d, r, rgb, sink=0.4, glow=False, spin=0.0):
        """Flattened ellipsoid stuck onto a host ellipsoid surface (local z = surface normal)."""
        p, n = on_ell(host_c, host_r, d)
        return self.ell(name, p + n * (r[2] * (1 - 2 * sink)), r, rgb, R=face(n) @ Matrix.Rotation(spin, 4, "Z"), glow=glow)

    def cone(self, name, base, tip, r0, r1, rgb, seg=24, glow=False, squash=1.0):
        base, tip = Vector(base), Vector(tip); ax = tip - base
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r0, radius2=max(r1, 1e-4), depth=ax.length)
        M = Matrix.Translation((base + tip) / 2) @ face(ax.normalized()) @ Matrix.Diagonal((1, squash, 1, 1))
        return self._add(name, bm, M, rgb, glow)

    def tube(self, name, ctrl, rfn, rgb, t0=0.0, t1=1.0, n=28, K=20, glow=False, flat=1.0):
        """Tapered tube along a Catmull-Rom path through ctrl, radius rfn(t), for t in [t0, t1]."""
        P = [Vector(p) for p in ctrl]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
        def path(t):
            seg = min(int(t * (len(P) - 3)), len(P) - 4); u = t * (len(P) - 3) - seg
            p0, p1, p2, p3 = P[seg:seg + 4]
            return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)
        ts = [t0 + (t1 - t0) * i / n for i in range(n + 1)]
        pts = [path(t) for t in ts]
        bm = bmesh.new(); rings = []
        nrm = None
        for i, t in enumerate(ts):
            tan = (pts[min(i + 1, n)] - pts[max(i - 1, 0)]).normalized()
            if nrm is None: nrm = tan.cross(V(0, 0, 1)) if abs(tan.z) < 0.9 else tan.cross(V(1, 0, 0))
            nrm = (nrm - tan * nrm.dot(tan)).normalized(); bi = tan.cross(nrm)
            r = rfn(t)
            rings.append([bm.verts.new(pts[i] + (nrm * math.cos(a) * flat + bi * math.sin(a)) * r)
                          for a in (2 * math.pi * k / K for k in range(K))])
        for a, b in zip(rings, rings[1:]):
            for k in range(K): bm.faces.new((a[k], a[(k + 1) % K], b[(k + 1) % K], b[k]))
        bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
        return self._add(name, bm, Matrix.Identity(4), rgb, glow)

    def torus(self, name, c, R, r, rgb, rot=(0, 0, 0), U=48, Vn=10, glow=False, arc=None):
        """Ring in the local XY plane. arc=(a0, a1) in radians makes an open arc with capped ends."""
        bm = bmesh.new(); vs = []
        closed = arc is None; a0, a1 = arc or (0, 2 * math.pi)
        n = U if closed else U + 1
        for i in range(n):
            a = a0 + (a1 - a0) * i / U
            vs.append([bm.verts.new(V((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
                       for b in (2 * math.pi * j / Vn for j in range(Vn))])
        for i in range(U if closed else U):
            i2 = (i + 1) % n
            for j in range(Vn):
                bm.faces.new((vs[i][j], vs[i2][j], vs[i2][(j + 1) % Vn], vs[i][(j + 1) % Vn]))
        if not closed:
            bm.faces.new(vs[0][::-1]); bm.faces.new(vs[-1])
        return self._add(name, bm, Matrix.Translation(c) @ Euler(rot).to_matrix().to_4x4(), rgb, glow)

    def blade(self, name, base, d, h, w, rgb, flat=0.35, glow=False, sides=4, twist=0.0):
        """Crystal blade whose bottom tip sits at base and which points along d (wing feathers, spikes)."""
        d = Vector(d).normalized()
        x = d.cross(V(0, 1, 0))                           # keep the flat side facing the front camera
        x = x.normalized() if x.length > 1e-4 else V(1, 0, 0)
        y = d.cross(x)
        Rb = Matrix((x, y, d)).transposed().to_4x4()
        R = Rb @ Matrix.Rotation(twist, 4, "Z") @ Matrix.Diagonal((1, flat, 1, 1))
        return self.crystal(name, Vector(base) + d * (0.4 * h), h, w, rgb, R=R, sides=sides, glow=glow)

    def crystal(self, name, c, h, w, rgb, rot=(0, 0, 0), sides=4, glow=False, R=None):
        """Bipyramid gem/crystal: height h, half-width w."""
        bm = bmesh.new(); top = bm.verts.new(V(0, 0, h * 0.6)); bot = bm.verts.new(V(0, 0, -h * 0.4))
        ring = [bm.verts.new(V(w * math.cos(2 * math.pi * k / sides), w * math.sin(2 * math.pi * k / sides), 0)) for k in range(sides)]
        for k in range(sides):
            a, b = ring[k], ring[(k + 1) % sides]
            bm.faces.new((a, b, top)); bm.faces.new((b, a, bot))
        Rm = R if R is not None else Euler(rot).to_matrix().to_4x4()
        ob = self._add(name, bm, Matrix.Translation(c) @ Rm, rgb, glow)
        ob.data.polygons.foreach_set("use_smooth", [False] * len(ob.data.polygons))
        return ob

    # ------------------------------------------------------------------ output
    def _palette(self):
        import numpy as np
        img = bpy.data.images.new(f"{self.name}_Texture", TEX, TEX)
        px = np.ones((TEX, TEX, 4), np.float32); cs = int(TEX * PAL) // CELLS     # rows bottom-up (Blender)
        for i, rgb in enumerate(self.colors):
            cx, cy = i % CELLS, i // CELLS
            px[cy * cs:(cy + 1) * cs, cx * cs:(cx + 1) * cs, :3] = rgb
        if getattr(self, "face_img", None) is not None:
            u0, v0, u1, v1 = FACE; a = self.face_img[::-1]          # top-down -> bottom-up
            px[int(v0 * TEX):int(v0 * TEX) + a.shape[0], int(u0 * TEX):int(u0 * TEX) + a.shape[1], :3] = a[:, :, :3]
        img.pixels.foreach_set(px.ravel())
        img.filepath_raw = os.path.join(self.out, f"{self.name}_Texture.png"); img.file_format = "PNG"; img.save()
        return img

    def _material(self, img, glow):
        m = bpy.data.materials.new(self.name + ("_Glow" if glow else "")); m.use_nodes = True
        nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = img; tx.interpolation = "Linear"
        nt.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.42
        if glow:
            nt.links.new(tx.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = 1.6
        return m

    def _join(self, objs, name, mat):
        if not objs: return None
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs: o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.join(); ob = bpy.context.active_object; ob.name = ob.data.name = name
        ob.data.materials.clear(); ob.data.materials.append(mat)
        return ob

    def finish(self, views=None, bg=(0.55, 0.78, 1.0), zoom=1.0):
        img = self._palette()
        main = self._join([o for o, g in self.parts if not g], self.name, self._material(img, False))
        glow = self._join([o for o, g in self.parts if g], self.name + "_Glow", self._material(img, True))
        objs = [o for o in (main, glow) if o]
        # pivot: centre of the combined bounding box, so the pet hovers around its origin
        lo = V(*[min((o.matrix_world @ Vector(b))[i] for o in objs for b in o.bound_box) for i in range(3)])
        hi = V(*[max((o.matrix_world @ Vector(b))[i] for o in objs for b in o.bound_box) for i in range(3)])
        ctr = (lo + hi) / 2
        for o in objs: o.data.transform(Matrix.Translation(-ctr))
        dims = hi - lo
        tris = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs}
        print("TRIS", tris, f"DIMS {dims.x:.2f} x {dims.y:.2f} x {dims.z:.2f} studs")

        base = os.path.join(self.out, self.name)
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs: o.select_set(True)
        bpy.ops.export_scene.fbx(filepath=base + ".fbx", use_selection=True, path_mode="COPY", embed_textures=True,
                                 mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)
        bpy.ops.wm.obj_export(filepath=base + ".obj", export_selected_objects=True, export_materials=True,
                              path_mode="STRIP", export_triangulated_mesh=True)
        bpy.ops.export_scene.gltf(filepath=base + ".glb", export_format="GLB", use_selection=True)
        for o in objs:                                         # one OBJ per MeshPart too (Roblox imports these cleanly)
            if o is glow:
                bpy.ops.object.select_all(action="DESELECT"); o.select_set(True)
                bpy.ops.wm.obj_export(filepath=os.path.join(self.out, o.name + ".obj"), export_selected_objects=True,
                                      export_materials=False, export_triangulated_mesh=True)
        bpy.ops.wm.save_as_mainfile(filepath=base + ".blend")
        self._render(objs, dims, views or ["hero", "front", "side", "back"], bg, zoom)
        return tris, dims

    def _render(self, objs, dims, views, bg_col, zoom):
        sc = bpy.context.scene
        sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 64; sc.cycles.use_denoising = True
        sc.render.resolution_x = sc.render.resolution_y = 1000
        sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
        w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
        bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*bg_col, 1); bg.inputs[1].default_value = 0.85
        tgt = bpy.data.objects.new("Tgt", None); sc.collection.objects.link(tgt)
        def light(nm, loc, e, s):
            ld = bpy.data.lights.new(nm, "AREA"); ld.energy = e; ld.size = s
            lo = bpy.data.objects.new(nm, ld); lo.location = loc; sc.collection.objects.link(lo)
            lo.constraints.new("TRACK_TO").target = tgt
        light("Key", (-4, -6, 6), 900, 5); light("Fill", (6, -3, 1), 300, 6); light("Rim", (2, 6, 4), 600, 4)
        cd = bpy.data.cameras.new("Cam"); cd.lens = 50; cam = bpy.data.objects.new("Cam", cd)
        sc.collection.objects.link(cam); sc.camera = cam; cam.constraints.new("TRACK_TO").target = tgt
        dist = max(dims) * 2.25 / zoom
        dirs = {"hero": V(-0.75, -1, 0.35), "front": V(0, -1, 0.12), "side": V(-1, 0, 0.1), "back": V(0.7, 1, 0.45)}
        for nm in views:
            cam.location = dirs[nm].normalized() * dist
            sc.render.filepath = os.path.join(self.out, "previews", f"{self.name}_{nm}.png")
            bpy.ops.render.render(write_still=True)
