"""Base do estilo lowpoly (roda dentro do Blender 4.3): texturas em pixel art, materiais, geometria, luz e render.

Tudo é gerado por código: ~triângulos com flat shading + texturas pequenas (16–64 px) com filtro 'Closest'.
Origem: ferramentas/video/lowpoly1/cena.py (teste de 2026-11-26).
"""
import math
import os
import zlib

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Vector

GRANULA = True                    # grão de pixel nas cores chapadas (tira o ar de plástico)


# ============================================================================ cor e textura
def rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def escurece(c, f=.8):
    return tuple(int(v * f) for v in c)


def clareia(c, f=1.15):
    return tuple(min(255, int(v * f)) for v in c)


PELE = rgb('e0ac80')


def tela(w, h, cor):
    a = np.zeros((h, w, 3), np.uint8)
    a[:] = cor
    return a


def ret(a, x, y, w, h, cor):
    a[max(y, 0):y + h, max(x, 0):x + w] = cor


def ruido(a, cor, prob, seed):
    a[np.random.default_rng(seed).random(a.shape[:2]) < prob] = cor


def granula(a, seed, intensidade=1.0):
    """~30% dos pixels um tom acima/abaixo. A cor de pele nunca ganha grão (parece mancha)."""
    m = np.random.default_rng(seed).random(a.shape[:2])
    intensidade *= 1 - .65 * float(np.clip((a.mean() - 165) / 75, 0, 1))   # cores claras: grão discreto (branco virava granito)
    f = np.where(m < .16, 1 - .14 * intensidade, np.where(m > .86, 1 + .1 * intensidade, 1.0))[..., None]
    f = np.where((a == PELE).all(2, keepdims=True), 1.0, f)
    a[:] = np.clip(a * f, 0, 255).astype(np.uint8)


_IMG = {}


def imagem(nome, arr, grao=True):
    """arr: HxWx3 uint8, linha 0 = topo. Cacheada por nome."""
    if nome in _IMG:
        return _IMG[nome]
    if grao and GRANULA:
        arr = arr.copy()
        granula(arr, zlib.crc32(nome.encode()))
    h, w, _ = arr.shape
    img = bpy.data.images.new(nome, w, h, alpha=True)
    rgba = np.concatenate([arr[::-1].astype(np.float32) / 255, np.ones((h, w, 1), np.float32)], 2)
    img.pixels.foreach_set(rgba.ravel())
    img.pack()
    _IMG[nome] = img
    return img


# texturas prontas (todas pequenas; repetição por UV/projeção)
def tex_madeira(cor=rgb('a8693c'), tabua=8, n=32):
    a = tela(n, n, cor)
    for x in range(0, n, tabua):
        ret(a, x, 0, 1, n, escurece(cor, .62))
    for i, x in enumerate(range(0, n, tabua)):                 # emendas desencontradas
        ret(a, x, (i * 11) % n, tabua, 1, escurece(cor, .7))
    ruido(a, escurece(cor, .88), .15, 3)
    return a


def tex_azulejo(c1=rgb('e8eef2'), c2=None, rejunte=rgb('b8c0c8'), n=32, lado=8):
    a = tela(n, n, c1)
    if c2 is not None:
        for y in range(0, n, lado):
            for x in range(0, n, lado):
                if (x // lado + y // lado) % 2:
                    ret(a, x, y, lado, lado, c2)
    for v in range(0, n, lado):
        ret(a, v, 0, 1, n, rejunte)
        ret(a, 0, v, n, 1, rejunte)
    return a


def tex_tijolo(cor=rgb('b0553c'), argamassa=rgb('d8c8b0'), n=32):
    a = tela(n, n, cor)
    for y in range(0, n, 6):
        ret(a, 0, y, n, 1, argamassa)
        off = 0 if (y // 6) % 2 else 6
        for x in range(off, n, 12):
            ret(a, x, y, 1, 6, argamassa)
    ruido(a, escurece(cor, .85), .2, 5)
    return a


def tex_grama(cor=rgb('6fbf4a'), n=32):
    a = tela(n, n, cor)
    ruido(a, escurece(cor, .88), .25, 1)
    ruido(a, clareia(cor, 1.12), .10, 2)
    return a


def tex_asfalto(cor=rgb('4a4a52'), n=32):
    a = tela(n, n, cor)
    ruido(a, escurece(cor, .82), .3, 7)
    ruido(a, clareia(cor, 1.25), .06, 8)
    return a


def tex_calcada(cor=rgb('b8b4ac'), n=32, lado=8):
    a = tela(n, n, cor)
    for v in range(0, n, lado):
        ret(a, v, 0, 1, n, escurece(cor, .7))
        ret(a, 0, v, n, 1, escurece(cor, .7))
    ruido(a, escurece(cor, .9), .15, 9)
    return a


def tex_parede(cor, n=16):
    a = tela(n, n, cor)
    ruido(a, escurece(cor, .96), .12, 11)
    ruido(a, clareia(cor, 1.03), .08, 12)
    return a


def tex_tecido_listras(c1, c2, n=16, passo=4):
    a = tela(n, n, c1)
    for y in range(0, n, passo):
        ret(a, 0, y, n, passo // 2, c2)
    return a


def tex_janelas_predio(fachada, vidro=rgb('7fa6d8'), apagada=rgb('3d4f6e'), n=32, seed=0):
    a = tela(n, n, fachada)
    r = np.random.default_rng(seed)
    for y in range(3, n, 8):
        for x in range(3, n, 8):
            ret(a, x, y, 4, 5, vidro if r.random() < .6 else apagada)
            ret(a, x, y + 5, 4, 1, escurece(fachada, .75))
    return a


def tex_ceu(topo=rgb('6f8fe0'), meio=rgb('b9a6e8'), base=rgb('f2b8a8'), h=96):
    a = np.zeros((h, 4, 3), np.uint8)
    t0, t1, t2 = (np.array(c, np.float32) for c in (topo, meio, base))
    for y in range(h):
        t = y / (h - 1)
        a[y] = (t0 + (t1 - t0) * (t / .6) if t < .6 else t1 + (t2 - t1) * ((t - .6) / .4)).astype(np.uint8)
    return a


CEUS = {
    'entardecer': (rgb('6f8fe0'), rgb('b9a6e8'), rgb('f2b8a8')),
    'dia': (rgb('4f9be8'), rgb('8cc4f0'), rgb('d8ecf8')),
    'noite': (rgb('0e1430'), rgb('26305e'), rgb('4a3e6e')),
}


# ============================================================================ materiais
_MAT = {}


def _lin(c):
    return [(v / 255) ** 2.2 for v in c]


def mat_img(nome, img, emissao=False, escala_box=None, forca=1.0):
    """Textura em pixel (Closest). escala_box: projeção em caixa por coordenada do objeto (dispensa UV)."""
    chave = ('img', nome)
    if chave in _MAT:
        return _MAT[chave]
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    tx = nt.nodes.new('ShaderNodeTexImage')
    tx.image = img
    tx.interpolation = 'Closest'
    if escala_box:
        tx.projection, tx.projection_blend = 'BOX', 0
        co = nt.nodes.new('ShaderNodeTexCoord')
        mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (escala_box,) * 3
        nt.links.new(co.outputs['Object'], mp.inputs['Vector'])
        nt.links.new(mp.outputs[0], tx.inputs['Vector'])
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    if emissao:
        sh = nt.nodes.new('ShaderNodeEmission')
        sh.inputs['Strength'].default_value = forca
    else:
        sh = nt.nodes.new('ShaderNodeBsdfDiffuse')
    nt.links.new(tx.outputs['Color'], sh.inputs['Color'])
    nt.links.new(sh.outputs[0], out.inputs['Surface'])
    m['tex_node'] = tx.name
    _MAT[chave] = m
    return m


def mat_cor(cor, grao=True, nome=None):
    """Cor chapada; com grão vira textura 16 px projetada em caixa."""
    nome = nome or 'c_%02x%02x%02x' % tuple(cor) + ('' if grao else '_liso')
    if ('cor', nome) in _MAT:
        return _MAT[('cor', nome)]
    if grao and GRANULA and tuple(cor) != PELE:
        m = mat_img(nome, imagem('g_' + nome, tela(16, 16, cor)), escala_box=2.5)
    else:
        m = bpy.data.materials.new(nome)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        sh = nt.nodes.new('ShaderNodeBsdfDiffuse')
        sh.inputs['Color'].default_value = (*_lin(cor), 1)
        out = nt.nodes.new('ShaderNodeOutputMaterial')
        nt.links.new(sh.outputs[0], out.inputs['Surface'])
    m.diffuse_color = (*_lin(cor), 1)
    _MAT[('cor', nome)] = m
    return m


def mat_luz(cor, forca=4.0):
    """Superfície que emite luz (lâmpada, tela, janela)."""
    nome = 'luz_%02x%02x%02x_%g' % (*cor, forca)
    if ('luz', nome) in _MAT:
        return _MAT[('luz', nome)]
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    sh = nt.nodes.new('ShaderNodeEmission')
    sh.inputs['Color'].default_value = (*_lin(cor), 1)
    sh.inputs['Strength'].default_value = forca
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(sh.outputs[0], out.inputs['Surface'])
    _MAT[('luz', nome)] = m
    return m


def mat_vidro(cor=rgb('a8d0e8'), alfa=.35):
    nome = 'vidro_%02x%02x%02x' % cor
    if ('vidro', nome) in _MAT:
        return _MAT[('vidro', nome)]
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    d = nt.nodes.new('ShaderNodeBsdfDiffuse')
    d.inputs['Color'].default_value = (*_lin(cor), 1)
    t = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value = 1 - alfa
    nt.links.new(d.outputs[0], mix.inputs[1])
    nt.links.new(t.outputs[0], mix.inputs[2])
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    _MAT[('vidro', nome)] = m
    return m


# ============================================================================ geometria
def colecao():
    return bpy.context.scene.collection


def objeto(nome, bm, mats, pai=None, loc=(0, 0, 0), rot=None):
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    for m in mats if isinstance(mats, (list, tuple)) else [mats]:
        me.materials.append(m)
    ob = bpy.data.objects.new(nome, me)
    colecao().objects.link(ob)
    ob.parent = pai
    ob.location = loc
    if rot is not None:
        ob.rotation_euler = Euler(rot)
    for p in me.polygons:
        p.use_smooth = False
    return ob


def vazio(nome, pai=None, loc=(0, 0, 0), rot_z=0.0, escala=1.0):
    e = bpy.data.objects.new(nome, None)
    colecao().objects.link(e)
    e.parent = pai
    e.location = loc
    e.rotation_euler = Euler((0, 0, math.radians(rot_z)))
    e.scale = (escala,) * 3
    return e


def prisma(aneis, lados=8, fecha_base=True, fecha_topo=True, rot0=None):
    """Sólido por anéis: [(z, rx, ry)]; rx=0 vira ponta. Base de quase tudo (troncos, frascos, membros)."""
    bm = bmesh.new()
    rot0 = math.pi / lados if rot0 is None else rot0
    anel_v = []
    for z, rx, ry in aneis:
        if rx == 0:
            anel_v.append([bm.verts.new((0, 0, z))])
            continue
        anel_v.append([bm.verts.new((rx * math.cos(rot0 + 2 * math.pi * i / lados),
                                     ry * math.sin(rot0 + 2 * math.pi * i / lados), z)) for i in range(lados)])
    for a, b in zip(anel_v, anel_v[1:]):
        if len(b) == 1:
            for i in range(lados):
                bm.faces.new((a[i], a[(i + 1) % lados], b[0]))
        elif len(a) == 1:
            for i in range(lados):
                bm.faces.new((b[(i + 1) % lados], b[i], a[0]))
        else:
            for i in range(lados):
                bm.faces.new((a[i], a[(i + 1) % lados], b[(i + 1) % lados], b[i]))
    if fecha_base and len(anel_v[0]) > 1:
        bm.faces.new(list(reversed(anel_v[0])))
    if fecha_topo and len(anel_v[-1]) > 1:
        bm.faces.new(anel_v[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def revolve(perfil, lados=8, **kw):
    """perfil: [(z, r)] -> prisma redondo."""
    return prisma([(z, r, r) for z, r in perfil], lados, **kw)


def caixa(sx, sy, sz, z0=0.0, x0=0.0, y0=0.0):
    """Caixa centrada em x0,y0 com base em z0."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * sx + x0, v.co.y * sy + y0, (v.co.z + .5) * sz + z0))
    return bm


def bolha(raio, achata=1.0, seed=0, jitter=.12, sub=1):
    """Icosfera baixa com vértices sacudidos: copa, arbusto, pedra, nuvem."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=raio)
    r = np.random.default_rng(seed)
    for v in bm.verts:
        v.co *= 1 + (r.random() - .5) * 2 * jitter
        v.co.z *= achata
    return bm


def junta(*bms):
    """Une vários bmesh num só (menos objetos = cena mais leve)."""
    base = bms[0]
    for b in bms[1:]:
        me = bpy.data.meshes.new('_tmp')
        b.to_mesh(me)
        b.free()
        base.from_mesh(me)
        bpy.data.meshes.remove(me)
    return base


def uv_frente(bm, x0, x1, z0, z1, costas_uv=None, limite=0.2, mat_lado=None):
    """Projeção plana de frente (-Y) para faces viradas para a câmera; o resto vai para costas_uv."""
    bm.normal_update()
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        frente = f.normal.y < limite
        if not frente and mat_lado is not None:
            f.material_index = mat_lado
        for l in f.loops:
            if frente or costas_uv is None:
                l[uv].uv = ((l.vert.co.x - x0) / (x1 - x0), (l.vert.co.z - z0) / (z1 - z0))
            else:
                l[uv].uv = costas_uv


def uv_caixa(bm, escala):
    """UV por projeção em caixa (repetição da textura a cada 1/escala metros)."""
    bm.normal_update()
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        for l in f.loops:
            c = l.vert.co
            if abs(n.z) > .7:
                l[uv].uv = (c.x * escala, c.y * escala)
            elif abs(n.x) > abs(n.y):
                l[uv].uv = (c.y * escala, c.z * escala)
            else:
                l[uv].uv = (c.x * escala, c.z * escala)


def plano(sx, sy, z=0.0, escala_uv=None, x0=0.0, y0=0.0):
    bm = bmesh.new()
    vs = [bm.verts.new((x0 + px * sx / 2, y0 + py * sy / 2, z)) for px, py in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    bm.faces.new(vs)
    if escala_uv:
        uv_caixa(bm, escala_uv)
    return bm


def parede(x0, y0, x1, y1, altura, esp=.1):
    """Parede reta de (x0,y0) a (x1,y1), com espessura."""
    dx, dy = x1 - x0, y1 - y0
    comp = math.hypot(dx, dy)
    bm = caixa(comp, esp, altura)
    ang = math.atan2(dy, dx)
    for v in bm.verts:
        x, y = v.co.x, v.co.y
        v.co.x = (x0 + x1) / 2 + x * math.cos(ang) - y * math.sin(ang)
        v.co.y = (y0 + y1) / 2 + x * math.sin(ang) + y * math.cos(ang)
    return bm


# ============================================================================ cena, luz, câmera, render
def limpa():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _IMG.clear()
    _MAT.clear()


def mundo(cor=(.55, .6, .8), forca=.9):
    sc = bpy.context.scene
    w = sc.world or bpy.data.worlds.new('mundo')
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (*cor, 1)
    bg.inputs['Strength'].default_value = forca


def sol(elev=52, azim=-30, energia=3.2, cor=(1, .96, .9)):
    s = bpy.data.lights.new('sol', 'SUN')
    s.energy = energia
    s.angle = math.radians(2)
    s.color = cor
    o = bpy.data.objects.new('sol', s)
    colecao().objects.link(o)
    o.rotation_euler = Euler((math.radians(90 - elev), 0, math.radians(azim)))
    return o


def luz_area(loc, tamanho=2.0, energia=300, cor=(1, .93, .82)):
    l = bpy.data.lights.new('area', 'AREA')
    l.energy = energia
    l.size = tamanho
    l.color = cor
    o = bpy.data.objects.new('area', l)
    colecao().objects.link(o)
    o.location = loc
    return o


def luz_ponto(loc, energia=60, cor=(1, .85, .6), raio=.05):
    l = bpy.data.lights.new('ponto', 'POINT')
    l.energy = energia
    l.color = cor
    l.shadow_soft_size = raio
    o = bpy.data.objects.new('ponto', l)
    colecao().objects.link(o)
    o.location = loc
    return o


def camera(pos=(0, -4, 1.5), alvo=(0, 0, 1), lente=30, orto=None):
    sc = bpy.context.scene
    c = bpy.data.cameras.new('cam')
    c.lens = lente
    c.sensor_fit = 'VERTICAL'
    if orto:
        c.type = 'ORTHO'
        c.ortho_scale = orto
    o = bpy.data.objects.new('cam', c)
    colecao().objects.link(o)
    sc.camera = o
    aponta(o, pos, alvo)
    return o


def aponta(cam, pos, alvo):
    cam.location = Vector(pos)
    cam.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()


def configura_render(w=270, h=480, amostras=16):
    """Eevee Next não compila na GPU do PC do Arthur (HW_UNSUPPORTED): Cycles na CPU + denoise, metade dos núcleos."""
    sc = bpy.context.scene
    r = sc.render
    r.engine = 'CYCLES'
    cy = sc.cycles
    cy.device = 'CPU'
    cy.samples = amostras
    cy.use_adaptive_sampling = True
    cy.use_denoising = True
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces = 3, 2, 0, 2
    cy.transparent_max_bounces = 4
    cy.pixel_filter_type = 'BOX'
    r.threads_mode = 'FIXED'
    r.threads = max(1, (os.cpu_count() or 2) // 2)
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGB'
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'


def renderiza(caminho):
    sc = bpy.context.scene
    sc.render.filepath = str(caminho)
    bpy.ops.render.render(write_still=True)


# ============================================================================ tremido (vértices presos a uma grade da tela)
_ORIG = {}


def prepara_tremido():
    _ORIG.clear()
    for ob in bpy.context.scene.objects:
        if ob.type == 'MESH':
            a = np.empty(len(ob.data.vertices) * 3, np.float32)
            ob.data.vertices.foreach_get('co', a)
            _ORIG[ob.name] = a.reshape(-1, 3)


def tremido(cam, grade=(135, 240)):
    """Chamar a cada quadro, depois de posar tudo. grade = metade da resolução (tremido visível)."""
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    w, h = sc.render.resolution_x, sc.render.resolution_y
    ay = cam.data.angle_y
    ax = 2 * math.atan(math.tan(ay / 2) * w / h)
    passo = np.array([2 * math.tan(ax / 2) / grade[0], 2 * math.tan(ay / 2) / grade[1]])
    C = np.array(cam.matrix_world.inverted())
    for ob in sc.objects:
        if ob.name not in _ORIG:
            continue
        v = _ORIG[ob.name]
        Mv = C @ np.array(ob.matrix_world)
        hv = np.c_[v, np.ones(len(v))] @ Mv.T
        d = -hv[:, 2]
        ok = d > .05
        ndc = hv[ok, :2] / d[ok, None]
        hv[ok, :2] = np.round(ndc / passo) * passo * d[ok, None]
        loc = hv @ np.linalg.inv(Mv).T
        ob.data.vertices.foreach_set('co', loc[:, :3].astype(np.float32).ravel())
        ob.data.update()
