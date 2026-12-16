"""Original flat vector illustrations for The 2027 Money Map.

Every function returns an SVG string drawn on a 400x260 canvas, in one
shared palette so the book reads as one system.
"""

G = "#0E5A3A"      # deep green
G2 = "#1F7A52"     # mid green
GL = "#DCEFE4"     # light green tint
GOLD = "#E9A63B"
GOLD_L = "#FBE7C2"
CORAL = "#E0573A"
CREAM = "#FFF8EC"
INK = "#1C2B24"
GREY = "#C9D3CD"
WHITE = "#FFFFFF"
SKIN = "#8A5A3B"
RED = "#9B1D3A"
TEAL = "#2B8C8C"


def frame(inner, bg=GL, accent=GOLD_L):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 260" class="illus" role="img">
<rect width="400" height="260" rx="22" fill="{CREAM}"/>
<circle cx="200" cy="132" r="112" fill="{bg}"/>
<circle cx="330" cy="58" r="26" fill="{accent}"/>
<circle cx="68" cy="196" r="16" fill="{accent}"/>
<ellipse cx="200" cy="228" rx="150" ry="10" fill="{INK}" opacity=".08"/>
{inner}
</svg>"""


def sparkle(x, y, s=10, c=GOLD):
    return (f'<path d="M{x} {y-s} Q{x} {y} {x+s} {y} Q{x} {y} {x} {y+s} '
            f'Q{x} {y} {x-s} {y} Q{x} {y} {x} {y-s}Z" fill="{c}"/>')


def steam(x, y):
    return "".join(
        f'<path d="M{x+i*16} {y} q-8 -12 0 -24 q8 -12 0 -24" stroke="{GREY}" '
        f'stroke-width="4" fill="none" stroke-linecap="round"/>' for i in range(3))


def lunch():
    rice = "".join(f'<circle cx="{150+ (i*37)%90}" cy="{140+(i*23)%22}" r="5" fill="{CORAL if i%3 else GOLD}"/>'
                   for i in range(22))
    return frame(f"""
<rect x="232" y="120" width="120" height="96" rx="14" fill="{G}"/>
<rect x="232" y="110" width="120" height="24" rx="10" fill="{G2}"/>
<rect x="276" y="102" width="32" height="12" rx="6" fill="{INK}"/>
<rect x="250" y="150" width="84" height="40" rx="8" fill="{WHITE}" opacity=".9"/>
<text x="306" y="176" font-family="Fraunces, serif" font-size="15" font-weight="700" fill="{G}" text-anchor="middle">LUNCH</text>
<path d="M120 150 h150 l-14 70 h-122z" fill="{WHITE}" stroke="{GREY}" stroke-width="3"/>
<path d="M120 150 l20 -40 h110 l20 40z" fill="{WHITE}" stroke="{GREY}" stroke-width="3"/>
<ellipse cx="195" cy="150" rx="70" ry="18" fill="{GOLD_L}"/>
{rice}
<path d="M210 128 q30 -20 46 4 q6 14 -12 18 q-22 4 -34 -22z" fill="#B5652B"/>
<rect x="250" y="118" width="22" height="8" rx="4" fill="{CREAM}" transform="rotate(30 250 118)"/>
{steam(168, 104)}
<rect x="96" y="120" width="8" height="90" rx="4" fill="{GREY}"/>
<ellipse cx="100" cy="116" rx="12" ry="18" fill="{GREY}"/>
""")


def zobo():
    def bottle(x, fill, label):
        return f"""
<rect x="{x+14}" y="68" width="22" height="18" rx="4" fill="{INK}"/>
<path d="M{x+10} 86 h30 q10 14 10 30 v90 q0 12 -12 12 h-26 q-12 0 -12 -12 v-90 q0 -16 10 -30z" fill="{fill}"/>
<rect x="{x}" y="140" width="50" height="40" rx="6" fill="{WHITE}"/>
<text x="{x+25}" y="165" font-family="Inter, sans-serif" font-size="11" font-weight="800" fill="{INK}" text-anchor="middle">{label}</text>
<rect x="{x+8}" y="96" width="6" height="36" rx="3" fill="{WHITE}" opacity=".45"/>"""
    ice = "".join(f'<rect x="{x}" y="{y}" width="22" height="22" rx="5" fill="#E8F6FA" stroke="#B9E0EA" stroke-width="2" transform="rotate({r} {x} {y})"/>'
                  for x, y, r in [(92, 196, 12), (300, 192, -10), (316, 172, 20)])
    petals = "".join(f'<ellipse cx="96" cy="96" rx="12" ry="24" fill="{RED}" transform="rotate({a} 96 120)"/>' for a in range(0, 360, 72))
    return frame(f"""
{petals}<circle cx="96" cy="120" r="8" fill="{GOLD}"/>
{bottle(128, RED, 'ZOBO')}{bottle(186, '#E8D6B5', 'KUNU')}{bottle(244, GOLD, 'JUICE')}
{ice}{sparkle(330, 120)}{sparkle(70, 60, 7)}
""")


def laundry():
    shirts = "".join(f'<rect x="96" y="{196-i*22}" width="110" height="20" rx="6" fill="{c}"/>'
                     f'<rect x="140" y="{196-i*22}" width="22" height="20" fill="{WHITE}" opacity=".35"/>'
                     for i, c in enumerate([G, CORAL, TEAL, GOLD]))
    return frame(f"""
{shirts}
<path d="M250 70 q0 -12 12 -12 q12 0 12 12 q0 8 -12 14" stroke="{INK}" stroke-width="4" fill="none"/>
<path d="M262 84 l-56 34 h112z" stroke="{INK}" stroke-width="4" fill="none" stroke-linejoin="round"/>
<path d="M214 118 h96 l12 30 h-22 v62 h-76 v-62 h-22z" fill="{WHITE}" stroke="{GREY}" stroke-width="3"/>
<path d="M248 118 l14 20 l14 -20" stroke="{GREY}" stroke-width="3" fill="none"/>
<path d="M300 210 q-4 -26 20 -30 h30 q8 0 8 10 v20z" fill="{G}"/>
<rect x="318" y="168" width="30" height="10" rx="5" fill="{INK}"/>
{sparkle(84, 80)}{sparkle(330, 110, 7)}
""")


def pos():
    keys = "".join(f'<rect x="{168+(i%3)*24}" y="{150+(i//3)*18}" width="18" height="12" rx="3" fill="{GREY}"/>' for i in range(9))
    notes = "".join(f'<g transform="rotate({r} {x} {y})"><rect x="{x}" y="{y}" width="80" height="40" rx="5" fill="{c}" stroke="{G}" stroke-width="2"/>'
                    f'<text x="{x+40}" y="{y+27}" font-family="Inter, sans-serif" font-size="16" font-weight="800" fill="{G}" text-anchor="middle">₦</text></g>'
                    for x, y, r, c in [(250, 160, -8, "#CFE8D6"), (262, 172, 6, "#E3F1D9")])
    return frame(f"""
<path d="M60 92 q140 -80 280 0z" fill="{GOLD}"/>
<path d="M60 92 q35 -46 70 0 q35 -46 70 0 q35 -46 70 0 q35 -46 70 0" fill="{CORAL}"/>
<rect x="197" y="92" width="6" height="40" fill="{INK}"/>
<rect x="150" y="104" width="100" height="120" rx="16" fill="{INK}"/>
<rect x="162" y="114" width="76" height="30" rx="6" fill="#9FE3BE"/>
<text x="200" y="134" font-family="Inter, sans-serif" font-size="12" font-weight="800" fill="{G}" text-anchor="middle">₦10,000 ✓</text>
{keys}
<rect x="160" y="96" width="80" height="14" rx="4" fill="{WHITE}"/>
{notes}
{sparkle(110, 150)}
""")


def gas():
    return frame(f"""
<rect x="170" y="62" width="20" height="16" rx="4" fill="{INK}"/>
<rect x="160" y="74" width="40" height="12" rx="6" fill="{INK}"/>
<path d="M130 120 q0 -36 50 -36 q50 0 50 36 v80 q0 14 -14 14 h-72 q-14 0 -14 -14z" fill="{CORAL}"/>
<rect x="130" y="130" width="100" height="10" fill="{WHITE}" opacity=".35"/>
<rect x="130" y="180" width="100" height="10" fill="{WHITE}" opacity=".35"/>
<text x="180" y="168" font-family="Inter, sans-serif" font-size="15" font-weight="800" fill="{WHITE}" text-anchor="middle">12.5kg</text>
<path d="M290 176 q-26 -24 -6 -58 q4 18 16 20 q-2 -24 14 -40 q2 30 20 44 q14 22 -6 34 q-18 12 -38 0z" fill="{GOLD}"/>
<path d="M300 176 q-8 -16 4 -30 q4 12 12 12 q6 14 -4 20 q-6 2 -12 -2z" fill="{CORAL}"/>
<circle cx="84" cy="96" r="30" fill="{WHITE}" stroke="{G}" stroke-width="5"/>
<path d="M84 76 v20 l14 10" stroke="{G}" stroke-width="5" fill="none" stroke-linecap="round"/>
<path d="M62 200 h60" stroke="{G}" stroke-width="5" stroke-linecap="round"/>
<path d="M76 186 h46" stroke="{G2}" stroke-width="5" stroke-linecap="round" opacity=".6"/>
""")


def thrift():
    def hanger(x):
        return (f'<path d="M{x} 74 q0 -10 8 -10 q8 0 8 8 q0 6 -8 10 l-32 20 h64 l-32 -20" '
                f'stroke="{INK}" stroke-width="3" fill="none"/>')
    return frame(f"""
<rect x="70" y="62" width="260" height="8" rx="4" fill="{INK}"/>
<rect x="74" y="62" width="8" height="164" rx="4" fill="{INK}"/>
<rect x="318" y="62" width="8" height="164" rx="4" fill="{INK}"/>
{hanger(122)}{hanger(196)}{hanger(270)}
<path d="M98 102 h64 l16 30 h-18 v70 h-60 v-70 h-18z" fill="{TEAL}"/>
<path d="M174 102 h44 l20 120 h-84z" fill="{CORAL}"/>
<path d="M196 102 l-10 26 h20z" fill="{WHITE}" opacity=".5"/>
<path d="M246 102 h64 l10 40 h-14 v68 h-56 v-68 h-14z" fill="{GOLD}"/>
<rect x="262" y="120" width="32" height="6" rx="3" fill="{WHITE}" opacity=".5"/>
<g transform="rotate(-12 300 190)"><path d="M280 176 h48 v32 h-48 l-12 -16z" fill="{WHITE}" stroke="{G}" stroke-width="3"/>
<circle cx="282" cy="192" r="4" fill="{G}"/>
<text x="306" y="198" font-family="Inter, sans-serif" font-size="14" font-weight="800" fill="{G}" text-anchor="middle">₦5k</text></g>
""")


def hair():
    braids = "".join(f'<path d="M{150+i*12} 92 q{-6 if i%2 else 6} 60 {(-4 if i%2 else 4)} 130" stroke="{INK}" stroke-width="8" fill="none" stroke-linecap="round" stroke-dasharray="10 3"/>'
                     for i in range(9))
    return frame(f"""
{braids}
<ellipse cx="198" cy="118" rx="44" ry="54" fill="{SKIN}"/>
<path d="M150 104 q48 -70 96 0 q-48 -26 -96 0z" fill="{INK}"/>
<ellipse cx="182" cy="122" rx="5" ry="3" fill="{INK}"/>
<ellipse cx="214" cy="122" rx="5" ry="3" fill="{INK}"/>
<path d="M188 146 q10 8 20 0" stroke="{INK}" stroke-width="3" fill="none" stroke-linecap="round"/>
<rect x="186" y="168" width="24" height="30" fill="{SKIN}"/>
<path d="M150 230 q48 -50 96 0z" fill="{G}"/>
<circle cx="168" cy="222" r="3" fill="{GOLD}"/><circle cx="196" cy="214" r="3" fill="{GOLD}"/><circle cx="226" cy="222" r="3" fill="{GOLD}"/>
<rect x="290" y="90" width="20" height="110" rx="6" fill="{GOLD}" transform="rotate(18 300 145)"/>
<g transform="rotate(18 300 145)">{''.join(f'<rect x="{310}" y="{96+i*10}" width="22" height="4" rx="2" fill="{GOLD}"/>' for i in range(10))}</g>
{sparkle(100, 90)}{sparkle(322, 64, 7)}
""")


def cleaning():
    return frame(f"""
<path d="M112 140 h96 l-10 84 h-76z" fill="{TEAL}"/>
<rect x="106" y="132" width="108" height="14" rx="7" fill="{G}"/>
<ellipse cx="160" cy="134" rx="46" ry="6" fill="#BDE6F0"/>
<path d="M118 132 q42 -64 84 0" stroke="{INK}" stroke-width="4" fill="none"/>
<rect x="236" y="54" width="8" height="140" rx="4" fill="#B5652B" transform="rotate(10 240 124)"/>
<path d="M218 190 h52 l8 36 h-68z" fill="{GOLD}"/>
<path d="M222 226 v-12 M232 226 v-14 M242 226 v-12 M252 226 v-14 M262 226 v-12" stroke="{CREAM}" stroke-width="3"/>
<rect x="296" y="120" width="44" height="92" rx="10" fill="{CORAL}"/>
<rect x="306" y="98" width="24" height="24" rx="4" fill="{INK}"/>
<path d="M330 104 h18 v8 h-18z" fill="{INK}"/>
<rect x="304" y="150" width="28" height="30" rx="4" fill="{WHITE}" opacity=".85"/>
{sparkle(80, 90, 12)}{sparkle(110, 60, 7)}{sparkle(352, 80, 9, WHITE)}{sparkle(186, 96, 8)}
""")


def lessons():
    books = "".join(f'<rect x="{254+i*3}" y="{204-i*20}" width="{92-i*6}" height="18" rx="3" fill="{c}"/>'
                    for i, c in enumerate([G, CORAL, GOLD, TEAL]))
    return frame(f"""
<rect x="76" y="64" width="170" height="116" rx="8" fill="#B5652B"/>
<rect x="84" y="72" width="154" height="100" rx="4" fill="{G}"/>
<text x="161" y="108" font-family="Fraunces, serif" font-size="22" fill="{WHITE}" text-anchor="middle">a² + b² = c²</text>
<text x="161" y="140" font-family="Inter, sans-serif" font-size="14" fill="{GOLD_L}" text-anchor="middle">JAMB · WAEC</text>
<path d="M104 156 h40" stroke="{WHITE}" stroke-width="3" stroke-linecap="round" opacity=".7"/>
<rect x="150" y="180" width="22" height="44" fill="#8C4E22"/>
{books}
<path d="M262 92 l46 -20 l46 20 l-46 20z" fill="{INK}"/>
<path d="M280 100 v22 q28 16 56 0 v-22" fill="{INK}"/>
<path d="M352 92 v30" stroke="{GOLD}" stroke-width="3"/><circle cx="352" cy="124" r="5" fill="{GOLD}"/>
<rect x="104" y="196" width="10" height="56" rx="3" fill="{GOLD}" transform="rotate(-60 109 224)"/>
""")


def gifts():
    return frame(f"""
<path d="M270 60 q-24 0 -24 28 q0 22 24 34 q24 -12 24 -34 q0 -28 -24 -28z" fill="{CORAL}"/>
<path d="M270 122 q-6 30 6 60" stroke="{INK}" stroke-width="2" fill="none"/>
<path d="M318 80 q-18 0 -18 22 q0 18 18 26 q18 -8 18 -26 q0 -22 -18 -22z" fill="{GOLD}"/>
<path d="M318 128 q-10 30 -28 54" stroke="{INK}" stroke-width="2" fill="none"/>
<rect x="110" y="128" width="150" height="96" rx="8" fill="{G}"/>
<rect x="100" y="112" width="170" height="28" rx="8" fill="{G2}"/>
<rect x="174" y="112" width="22" height="112" fill="{GOLD}"/>
<path d="M185 112 q-44 -40 -50 -10 q-4 18 50 10z" fill="{GOLD}"/>
<path d="M185 112 q44 -40 50 -10 q4 18 -50 10z" fill="{GOLD}"/>
<path d="M74 92 q-12 -16 4 -24 q10 -4 14 8 q4 -12 14 -8 q16 8 4 24 l-18 18z" fill="{CORAL}"/>
{sparkle(320, 190)}{sparkle(90, 170, 7)}
""")


def accessories():
    return frame(f"""
<rect x="150" y="56" width="92" height="170" rx="16" fill="{INK}"/>
<rect x="158" y="70" width="76" height="140" rx="8" fill="{GL}"/>
<rect x="168" y="86" width="56" height="30" rx="6" fill="{G}"/>
<rect x="168" y="124" width="56" height="8" rx="4" fill="{GREY}"/>
<rect x="168" y="138" width="40" height="8" rx="4" fill="{GREY}"/>
<rect x="168" y="160" width="56" height="34" rx="6" fill="{GOLD_L}"/>
<rect x="268" y="130" width="62" height="92" rx="12" fill="{TEAL}"/>
<circle cx="299" cy="150" r="6" fill="#9FE3BE"/>
<rect x="282" y="168" width="34" height="6" rx="3" fill="{WHITE}" opacity=".6"/>
<path d="M299 130 q0 -40 -40 -50 q-20 -6 -18 -30" stroke="{INK}" stroke-width="5" fill="none" stroke-linecap="round"/>
<ellipse cx="94" cy="150" rx="24" ry="30" fill="{WHITE}" stroke="{GREY}" stroke-width="3"/>
<ellipse cx="104" cy="196" rx="20" ry="24" fill="{WHITE}" stroke="{GREY}" stroke-width="3"/>
<rect x="86" y="170" width="10" height="34" rx="5" fill="{WHITE}" stroke="{GREY}" stroke-width="3"/>
<path d="M82 92 l-8 22 h12 l-6 20 l18 -28 h-12 l8 -14z" fill="{GOLD}"/>
""")


def social():
    tiles = "".join(f'<rect x="{164+(i%3)*24}" y="{108+(i//3)*24}" width="20" height="20" rx="3" fill="{c}"/>'
                    for i, c in enumerate([CORAL, GOLD, TEAL, G2, GOLD_L, CORAL, TEAL, GOLD, G2]))
    return frame(f"""
<rect x="150" y="50" width="100" height="180" rx="16" fill="{INK}"/>
<rect x="158" y="64" width="84" height="152" rx="8" fill="{WHITE}"/>
<circle cx="178" cy="86" r="11" fill="{GOLD}"/>
<rect x="196" y="80" width="38" height="6" rx="3" fill="{GREY}"/>
<rect x="196" y="90" width="26" height="5" rx="2" fill="{GREY}"/>
{tiles}
<rect x="60" y="74" width="74" height="40" rx="14" fill="{CORAL}"/>
<path d="M84 114 l-6 14 l18 -14z" fill="{CORAL}"/>
<path d="M97 104 q-14 -10 -14 -18 q0 -8 8 -8 q6 0 6 6 q0 -6 6 -6 q8 0 8 8 q0 8 -14 18z" fill="{WHITE}"/>
<text x="120" y="100" font-family="Inter, sans-serif" font-size="12" font-weight="800" fill="{WHITE}" text-anchor="middle">24</text>
<rect x="266" y="150" width="86" height="64" rx="10" fill="{WHITE}" stroke="{GREY}" stroke-width="2"/>
<path d="M276 200 l18 -16 l14 10 l30 -26" stroke="{G}" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M330 168 h10 v10" stroke="{G}" stroke-width="5" fill="none" stroke-linecap="round"/>
<rect x="276" y="70" width="64" height="40" rx="14" fill="{G}"/>
<text x="308" y="96" font-family="Inter, sans-serif" font-size="13" font-weight="800" fill="{WHITE}" text-anchor="middle">DM ✓</text>
""")


def video():
    return frame(f"""
<circle cx="150" cy="108" r="58" fill="none" stroke="{GOLD}" stroke-width="12"/>
<rect x="122" y="70" width="56" height="96" rx="10" fill="{INK}"/>
<rect x="128" y="80" width="44" height="76" rx="5" fill="{CORAL}"/>
<path d="M144 106 l18 12 l-18 12z" fill="{WHITE}"/>
<path d="M150 166 v20 M150 186 l-30 40 M150 186 l30 40 M150 186 v40" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>
<rect x="222" y="86" width="130" height="90" rx="10" fill="{WHITE}" stroke="{GREY}" stroke-width="3"/>
<rect x="234" y="98" width="106" height="44" rx="6" fill="{GL}"/>
<rect x="234" y="150" width="40" height="10" rx="3" fill="{TEAL}"/>
<rect x="278" y="150" width="28" height="10" rx="3" fill="{GOLD}"/>
<rect x="310" y="150" width="30" height="10" rx="3" fill="{CORAL}"/>
<rect x="234" y="164" width="70" height="6" rx="3" fill="{G2}"/>
<path d="M296 94 v80" stroke="{CORAL}" stroke-width="3"/>
<text x="287" y="126" font-family="Inter, sans-serif" font-size="12" font-weight="800" fill="{G}" text-anchor="middle">CC</text>
{sparkle(330, 210)}{sparkle(76, 70, 8)}
""")


def design():
    swatches = "".join(f'<circle cx="{276+i*22}" cy="206" r="9" fill="{c}"/>' for i, c in enumerate([G, CORAL, GOLD, TEAL]))
    return frame(f"""
<rect x="94" y="58" width="212" height="136" rx="12" fill="{INK}"/>
<rect x="104" y="68" width="192" height="116" rx="6" fill="{WHITE}"/>
<rect x="114" y="78" width="92" height="96" rx="4" fill="{G}"/>
<circle cx="160" cy="112" r="20" fill="{GOLD}"/>
<rect x="124" y="144" width="72" height="8" rx="3" fill="{WHITE}"/>
<rect x="132" y="156" width="56" height="6" rx="3" fill="{GOLD_L}"/>
<rect x="216" y="80" width="70" height="10" rx="3" fill="{INK}"/>
<rect x="216" y="96" width="56" height="6" rx="3" fill="{GREY}"/>
<rect x="216" y="108" width="62" height="6" rx="3" fill="{GREY}"/>
<rect x="216" y="128" width="40" height="40" rx="4" fill="{CORAL}"/>
<rect x="262" y="128" width="24" height="40" rx="4" fill="{GOLD_L}"/>
<path d="M150 194 h100 l16 18 h-132z" fill="{GREY}"/>
{swatches}
<rect x="96" y="196" width="10" height="64" rx="3" fill="{CORAL}" transform="rotate(-62 101 228)"/>
""")


def va():
    return frame(f"""
<circle cx="300" cy="96" r="44" fill="{TEAL}"/>
<path d="M260 96 h80 M300 52 v88 M300 52 q-26 44 0 88 q26 -44 0 -88" stroke="{WHITE}" stroke-width="3" fill="none" opacity=".75"/>
<ellipse cx="300" cy="96" rx="44" ry="18" stroke="{WHITE}" stroke-width="3" fill="none" opacity=".75"/>
<rect x="96" y="92" width="172" height="110" rx="10" fill="{INK}"/>
<rect x="106" y="102" width="152" height="90" rx="4" fill="{WHITE}"/>
<rect x="116" y="112" width="60" height="70" rx="4" fill="{GL}"/>
<rect x="122" y="120" width="48" height="6" rx="3" fill="{G}"/>
<rect x="122" y="132" width="40" height="6" rx="3" fill="{GREY}"/>
<rect x="122" y="144" width="44" height="6" rx="3" fill="{GREY}"/>
<rect x="186" y="112" width="62" height="40" rx="4" fill="{GOLD_L}"/>
<path d="M190 116 l27 18 l27 -18" stroke="{GOLD}" stroke-width="3" fill="none"/>
<rect x="186" y="160" width="62" height="22" rx="4" fill="{GL}"/>
<path d="M78 202 h208 l-12 16 h-184z" fill="{GREY}"/>
<circle cx="104" cy="70" r="24" fill="{GOLD}"/>
<text x="104" y="79" font-family="Fraunces, serif" font-size="26" font-weight="700" fill="{WHITE}" text-anchor="middle">$</text>
<path d="M330 180 q20 -20 10 -40" stroke="{G}" stroke-width="4" fill="none" stroke-dasharray="6 6"/>
""")


def money_map():
    return frame(f"""
<path d="M70 70 l80 -16 l90 16 l90 -16 v150 l-90 16 l-90 -16 l-80 16z" fill="{WHITE}" stroke="{GREY}" stroke-width="3"/>
<path d="M150 54 v150 M240 70 v150" stroke="{GREY}" stroke-width="3"/>
<path d="M96 186 q30 -10 40 -40 q14 -40 60 -30 q40 10 56 -20 q14 -26 50 -24" stroke="{CORAL}" stroke-width="5" fill="none" stroke-dasharray="10 8" stroke-linecap="round"/>
<circle cx="96" cy="186" r="9" fill="{G}"/>
<path d="M302 52 q-18 0 -18 18 q0 14 18 34 q18 -20 18 -34 q0 -18 -18 -18z" fill="{G}"/>
<circle cx="302" cy="70" r="7" fill="{WHITE}"/>
<text x="196" y="210" font-family="Inter, sans-serif" font-size="20" font-weight="900" fill="{G}" text-anchor="middle">₦40k</text>
{sparkle(340, 150)}
""")


def customers():
    return frame(f"""
<rect x="86" y="64" width="150" height="56" rx="18" fill="{WHITE}" stroke="{GREY}" stroke-width="3"/>
<path d="M108 120 l-8 18 l26 -18z" fill="{WHITE}" stroke="{GREY}" stroke-width="3" stroke-linejoin="round"/>
<rect x="104" y="80" width="110" height="8" rx="4" fill="{GREY}"/>
<rect x="104" y="96" width="76" height="8" rx="4" fill="{GREY}"/>
<rect x="166" y="132" width="150" height="56" rx="18" fill="{G}"/>
<path d="M294 188 l8 18 l-26 -18z" fill="{G}"/>
<text x="241" y="166" font-family="Inter, sans-serif" font-size="14" font-weight="800" fill="{WHITE}" text-anchor="middle">Paid ✓ ₦12,000</text>
<path d="M310 64 l30 12 v26 q0 24 -30 36 q-30 -12 -30 -36 v-26z" fill="{GOLD}"/>
<path d="M298 98 l9 9 l17 -19" stroke="{WHITE}" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
{sparkle(80, 190)}
""")


def letter():
    return frame(f"""
<rect x="110" y="76" width="180" height="128" rx="8" fill="{WHITE}" stroke="{GREY}" stroke-width="3"/>
<path d="M110 84 l90 64 l90 -64" stroke="{GREY}" stroke-width="3" fill="none"/>
<path d="M200 124 q-22 -16 -22 -30 q0 -12 11 -12 q11 0 11 10 q0 -10 11 -10 q11 0 11 12 q0 14 -22 30z" fill="{CORAL}"/>
{sparkle(316, 90)}{sparkle(86, 120, 8)}{sparkle(300, 200, 6)}
""")


def cover_art():
    """Large map-route illustration for the cover (portrait 600x520)."""
    pins = "".join(
        f'<g transform="translate({x} {y})"><path d="M0 -34 q-20 0 -20 20 q0 16 20 38 q20 -22 20 -38 q0 -20 -20 -20z" fill="{c}"/>'
        f'<circle cx="0" cy="-14" r="8" fill="{CREAM}"/></g>'
        for x, y, c in [(118, 380, GOLD), (250, 248, CORAL), (390, 300, GOLD), (478, 140, CORAL)])
    coins = "".join(
        f'<g transform="translate({x} {y})"><circle r="{r}" fill="{GOLD}" stroke="#B87A1C" stroke-width="3"/>'
        f'<text y="{r*0.36}" font-family="Inter, sans-serif" font-size="{r}" font-weight="900" fill="#7A4E0E" text-anchor="middle">₦</text></g>'
        for x, y, r in [(86, 150, 30), (520, 400, 36), (160, 470, 22)])
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 520" class="cover-art">
<path d="M40 110 l170 -40 l180 40 l170 -40 v360 l-170 40 l-180 -40 l-170 40z" fill="#13684A" stroke="#2C8A63" stroke-width="3"/>
<path d="M210 70 v360 M390 110 v360" stroke="#2C8A63" stroke-width="3"/>
<path d="M70 200 q60 -20 100 10 t120 -10 M60 330 q80 30 150 0 t160 20 t150 -30" stroke="#1F7A57" stroke-width="10" fill="none" stroke-linecap="round"/>
<path d="M118 380 q40 -40 70 -80 q30 -50 62 -52 q60 -4 90 40 q30 40 50 12 q30 -60 88 -160" stroke="{CREAM}" stroke-width="6" fill="none" stroke-dasharray="14 12" stroke-linecap="round"/>
{pins}{coins}
<g transform="translate(478 140)"><rect x="-4" y="-96" width="6" height="62" fill="{CREAM}"/>
<path d="M2 -96 h58 l-12 16 l12 16 h-58z" fill="{GOLD}"/>
<text x="30" y="-74" font-family="Inter, sans-serif" font-size="14" font-weight="900" fill="#0B3F29" text-anchor="middle">2027</text></g>
</svg>"""


ILLUSTRATIONS = {
    "00-intro": money_map, "01-lunch-packs": lunch, "02-zobo-drinks": zobo,
    "03-laundry": laundry, "04-pos": pos, "05-gas-delivery": gas,
    "06-thrift": thrift, "07-hair": hair, "08-cleaning": cleaning,
    "09-lessons": lessons, "10-gifts": gifts, "11-accessories": accessories,
    "12-social-media": social, "13-video-ugc": video, "14-canva-design": design,
    "15-virtual-assistant": va, "16-money-map": money_map,
    "17-customers-money": customers, "18-closing": letter,
}
