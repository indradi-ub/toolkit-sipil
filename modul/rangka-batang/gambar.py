"""Pembuat gambar SVG rangka batang berlabel (tanpa pustaka tambahan)."""
from html import escape

WARNA = {"Tarik": "#1d4ed8", "Tekan": "#dc2626", "Tidak ada gaya": "#6b7280"}


def _fmt(v: float) -> str:
    return f"{v:g}"


def gambar_svg(geo: dict, batang: list, Pv: dict, Ph: dict, lebar_maks=820, tinggi_maks=520) -> str:
    """Hasilkan string SVG. batang: daftar {'nama','nilai','status'}; Pv/Ph: beban per simpul."""
    nodes, members, support = geo["nodes"], geo["members"], geo["support"]
    pad = 60
    xs = [p[0] for p in nodes.values()]
    ys = [p[1] for p in nodes.values()]
    xr = (max(xs) - min(xs)) or 1
    yr = (max(ys) - min(ys)) or 1
    skala = min((lebar_maks - 2 * pad) / xr, (tinggi_maks - 2 * pad) / yr)
    W = xr * skala + 2 * pad
    Ht = yr * skala + 2 * pad + 20

    def T(p):  # koordinat model -> koordinat layar (sumbu y dibalik)
        return (pad + (p[0] - min(xs)) * skala, pad + (max(ys) - p[1]) * skala)

    status = {b["nama"]: b["status"] for b in batang}
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{Ht:.0f}" '
           f'viewBox="0 0 {W:.0f} {Ht:.0f}" role="img" aria-label="Gambar rangka batang dengan gaya batang">',
           '<rect width="100%" height="100%" fill="#ffffff"/>',
           '<defs>'
           '<marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
           'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#b45309"/></marker></defs>']

    # tumpuan
    for n, jenis in support.items():
        x, y = T(nodes[n])
        if jenis == "sendi":
            out.append(f'<path d="M{x:.1f} {y:.1f} L{x-14:.1f} {y+24:.1f} L{x+14:.1f} {y+24:.1f}z" '
                       f'fill="none" stroke="#374151" stroke-width="2"/>'
                       f'<path d="M{x-20:.1f} {y+26:.1f}H{x+20:.1f}" stroke="#374151" stroke-width="2"/>')
        elif jenis == "rol":
            out.append(f'<path d="M{x:.1f} {y:.1f} L{x-14:.1f} {y+20:.1f} L{x+14:.1f} {y+20:.1f}z" '
                       f'fill="none" stroke="#374151" stroke-width="2"/>'
                       f'<circle cx="{x-7:.1f}" cy="{y+25:.1f}" r="4" fill="none" stroke="#374151" stroke-width="2"/>'
                       f'<circle cx="{x+7:.1f}" cy="{y+25:.1f}" r="4" fill="none" stroke="#374151" stroke-width="2"/>')
        else:  # rol pada dinding (reaksi horizontal)
            out.append(f'<circle cx="{x-9:.1f}" cy="{y:.1f}" r="5" fill="none" stroke="#374151" stroke-width="2"/>'
                       f'<path d="M{x-18:.1f} {y-16:.1f}V{y+16:.1f}" stroke="#374151" stroke-width="2"/>')
    if support.get("A") == "sendi" and support.get("B") == "rol_dinding":
        x, y = T(nodes["A"])  # sendi pada dinding: gambar garis dinding di kiri A juga
        out.append(f'<path d="M{x-18:.1f} {y-16:.1f}V{y+16:.1f}" stroke="#374151" stroke-width="2"/>')

    # batang
    for nm, a, b in members:
        (x1, y1), (x2, y2) = T(nodes[a]), T(nodes[b])
        warna = WARNA.get(status.get(nm, ""), "#6b7280")
        out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                   f'stroke="{warna}" stroke-width="3" stroke-linecap="round"/>')
    # label batang (digeser tegak lurus agar tidak menimpa garis)
    for nm, a, b in members:
        (x1, y1), (x2, y2) = T(nodes[a]), T(nodes[b])
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        dx, dy = x2 - x1, y2 - y1
        pj = (dx * dx + dy * dy) ** 0.5 or 1
        nx, ny = -dy / pj, dx / pj
        if ny > 0:  # utamakan label di sisi atas/kiri
            nx, ny = -nx, -ny
        warna = WARNA.get(status.get(nm, ""), "#6b7280")
        out.append(f'<text x="{mx + nx * 11:.1f}" y="{my + ny * 11 + 4:.1f}" font-size="20" '
                   f'font-weight="600" text-anchor="middle" fill="{warna}">{escape(nm)}</text>')

    # beban: Pv ke bawah (+), Ph ke kiri (+)
    for n, p in nodes.items():
        x, y = T(p)
        pv, ph = Pv.get(n, 0), Ph.get(n, 0)
        if abs(pv) > 1e-12:
            y0, y1 = (y - 38, y - 6) if pv > 0 else (y - 6, y - 38)
            out.append(f'<line x1="{x:.1f}" y1="{y0:.1f}" x2="{x:.1f}" y2="{y1:.1f}" stroke="#b45309" '
                       f'stroke-width="2" marker-end="url(#ah)"/>'
                       f'<text x="{x + 6:.1f}" y="{y - 30:.1f}" font-size="18" fill="#b45309">{_fmt(abs(pv))}</text>')
        if abs(ph) > 1e-12:
            x0, x1 = (x + 38, x + 6) if ph > 0 else (x + 6, x + 38)
            out.append(f'<line x1="{x0:.1f}" y1="{y:.1f}" x2="{x1:.1f}" y2="{y:.1f}" stroke="#b45309" '
                       f'stroke-width="2" marker-end="url(#ah)"/>'
                       f'<text x="{x + 40:.1f}" y="{y - 5:.1f}" font-size="18" fill="#b45309">{_fmt(abs(ph))}</text>')

    # simpul dan namanya
    for n, p in nodes.items():
        x, y = T(p)
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="#111827"/>')
        if p[1] <= min(ys) + 1e-9:
            ox, oy = (-16, 16)
            if support.get(n) in ("sendi", "rol"):
                oy = 44  # di bawah simbol tumpuan
        else:
            ox, oy = (-12, -10)
        out.append(f'<text x="{x + ox:.1f}" y="{y + oy:.1f}" font-size="20" font-weight="700" '
                   f'fill="#111827">{escape(n)}</text>')
    out.append("</svg>")
    return "".join(out)
