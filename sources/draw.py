"""Mehrno's two sets of compatible TrueType outlines, in design units.

Coordinates increase up and to the right. b is zero for Regular and one
for Bold. Joining edges match the parent family's two baselines exactly.
The repeatable terminal cuts and bowls below deliberately share curves.
"""

from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path


def draw(font, b):
    glyphs = {}
    lo = 9 * b
    hi = 76 + 51 * b
    cap = 667 + 10 * b

    def add(name, path):
        pen = TTGlyphPen(None)
        parse_path(path, pen)
        glyphs[name] = pen.glyph()

    def width(name):
        return font["hmtx"][name][0]

    def exit_at(name, lift=0):
        """End of a join on the reader's right."""
        x = width(name) + 10
        return f"L {x} {hi+lift} V {lo}"

    # Alef and lam. A two-facet reed cut at the top, with a lightly
    # bowed left edge. The isolated foot has a matching diagonal cut.
    add(
        "uni0627",
        f"""M {107-13*b} {-7+lo} Q {103-15*b} 320 {70-8*b} 598
        L {137+27*b} {cap} Q {142+28*b} {cap+4} {143+28*b} {cap-4}
        Q {167+37*b} 382 {157+38*b} {42+lo} Z""",
    )
    add(
        "uni0627.fina",
        f"""M {width('uni0627.fina')+10} {lo}
        Q {128-16*b} {lo} {111-13*b} {114+30*b}
        Q {87-13*b} 358 {65-9*b} 598 L {133+30*b} {cap}
        Q {138+32*b} {cap+4} {139+32*b} {cap-4}
        L {160+32*b} {172+27*b}
        Q {164+32*b} {hi} {249+35*b} {hi}
        L {width('uni0627.fina')+10} {hi} Z""",
    )
    for ending in ("init", "medi"):
        name = "uni0644." + ending
        stroke = f"""M -8 {lo} V {hi} L 5 {hi}
            Q 72 {hi} {101-23*b} {112+43*b}
            Q {82-31*b} 395 {55-29*b} 600
            L {122+11*b} {cap} Q {127+12*b} {cap+4} {128+12*b} {cap-5}
            Q {145+13*b} 382 {151+17*b} {122+54*b}"""
        if ending == "medi":
            stroke += f""" Q {186+10*b} {hi} 245 {hi} {exit_at(name)}
                 L 245 {lo} Q {176+11*b} {lo} {134+4*b} {46+10*b}
                 Q 91 {lo} 5 {lo} Z"""
        else:
            stroke += f" Q {149+14*b} {lo} 6 {lo} Z"
        add(name, stroke)

    # A single rising bowl for noon, lam, and yeh. The opening on the
    # left has room for a diacritic or a neighboring stroke at text size.
    def bowl_start(x=250):
        return f"""M {x} {-254+7*b}
            Q {59-7*b} {-254+7*b} {59-7*b} {-85+20*b}
            Q {59-7*b} {6+9*b} {117-2*b} {137+20*b}
            L {149+10*b} {118+18*b}
            Q {103+14*b} {9+16*b} {103+14*b} {-44+29*b}
            Q {103+14*b} {-168+46*b} {x+4} {-168+46*b}"""

    for kind in ("uni06BA", "uni0644"):
        for final in (False, True):
            name = kind + (".fina" if final else "")
            x = width(name) - 54
            path = bowl_start() + f""" Q 390 {-168+46*b} {x-47-21*b} {-46+20*b}"""
            if kind == "uni06BA":
                path += f""" Q {x-60-20*b} {17+10*b} {x-130-37*b} {126+15*b}
                    L {x-81-6*b} {240+32*b}
                    Q {x-78-6*b} {245+32*b} {x-75-6*b} {238+32*b}
                    Q {x-19} {157+38*b} {x-8} {98+46*b}"""
            else:
                path += f""" Q {x-75-23*b} 283 {x-122-27*b} 598
                    L {x-55+12*b} {cap} Q {x-50+12*b} {cap+4} {x-49+12*b} {cap-4}
                    Q {x-21+11*b} 371 {x-6} {99+50*b}"""
            if final:
                path += f""" Q {x+18} {hi} {x+54} {hi} {exit_at(name)}
                    Q {x+21} {lo} {x} {16+lo}"""
            path += f""" Q {x+1} {6+lo} {x+1} {-15+lo}
                 Q {x+1} {-101+lo} {x-76} {-163+lo}
                 Q 349 {-254+7*b} 250 {-254+7*b} Z"""
            add(name, path)
    add(
        "uni0649",
        bowl_start() + f"""
        Q 379 {-168+46*b} {519-8*b} {-69+12*b}
        Q {443-2*b} {-61+4*b} {385-10*b} {-41+3*b}
        Q {306-14*b} {-16+4*b} {306-14*b} {63+18*b}
        Q {306-14*b} 168 390 {275+37*b}
        Q 451 {352+33*b} {516+22*b} {352+33*b}
        Q {551+17*b} {352+33*b} {593+16*b} {335+28*b}
        L {563+12*b} {249+1*b}
        Q {539+10*b} 258 {509+6*b} 258
        Q 420 258 {351+12*b} {88+38*b}
        Q {401+18*b} {50+41*b} {515+20*b} {31+40*b}
        Q {581+17*b} {20+46*b} {581+17*b} {-38+25*b}
        Q {581+17*b} {-88+13*b} {550+16*b} {-119+11*b}
        Q 415 {-254+7*b} 250 {-254+7*b} Z""",
    )
    name = "uni0649.fina"
    add(
        name,
        bowl_start(274) + f""" Q 438 {-168+46*b} {580-5*b} {-90+26*b}
        Q 548 {-80+22*b} 451 {-63+15*b}
        Q {407-9*b} {-56+15*b} {407-9*b} {-28+11*b}
        Q {407-9*b} {hi} {527+11*b} {hi}
        {exit_at(name)} H {572+6*b}
        Q {643+10*b} {-15+15*b} {643+10*b} {-66+17*b}
        Q {643+10*b} {-122+13*b} {600+8*b} {-151+10*b}
        Q 445 {-254+7*b} 274 {-254+7*b} Z""",
    )

    # A high diagonal tip and a clear, forward sweep for reh and waw.
    for final in (False, True):
        name = "uni0631" + (".fina" if final else "")
        path = f"""M {32-9*b} {-211+lo}
             Q {220-32*b} {-123+42*b} {286-18*b} {37+36*b}
             Q {251-24*b} {138+41*b} {179-31*b} {231+24*b}
             L {227-11*b} {341+32*b}
             Q {231-10*b} {349+32*b} {236-10*b} {341+32*b}
             Q {309+1*b} {223+38*b} {323-2*b} {101+43*b}"""
        if final:
            path += f""" Q 361 {hi} 395 {hi} {exit_at(name)}
                  Q 364 {lo} {331-1*b} {33+lo}"""
        path += f""" Q {331-1*b} {27+9*b} {331-1*b} {21+9*b}
            Q {331-1*b} {-109+lo} {126+9*b} {-259+lo}
            Q {118+9*b} {-264+lo} {112+9*b} {-262+lo}
            L {31-9*b} {-222+lo} Q {25-9*b} {-217+lo} {32-9*b} {-211+lo} Z"""
        add(name, path)
        name = "uni0648" + (".fina" if final else "")
        loop = f"""M {49-16*b} {-208+lo}
            Q {257-21*b} {-127+36*b} {353-10*b} {0+lo}
            Q {112-7*b} {3+lo} {112-7*b} {143+21*b}
            Q {112-7*b} {211+32*b} {157-7*b} {285+34*b}
            Q {203+0*b} {359+38*b} {264+10*b} {359+38*b}
            Q {321+17*b} {359+38*b} {365+20*b} {278+42*b}
            Q {415+24*b} {186+42*b} {415+24*b} {hi}"""
        if final:
            loop += f""" {exit_at(name)} H {409+24*b}"""
        loop += f""" Q {398+15*b} {-128+lo} {184+16*b} {-251+lo}
            Q {173+15*b} {-258+lo} {165+15*b} {-255+lo}
            L {49-16*b} {-219+lo} Q {40-16*b} {-215+lo} {49-16*b} {-208+lo} Z
            M {367+2*b} {hi} Q {334+6*b} {273+6*b} {247+3*b} {273+6*b}
            Q {193+16*b} {273+6*b} {155+20*b} {165+34*b}
            Q {168+20*b} {80+51*b} {367+2*b} {hi} Z"""
        add(name, loop)

    # The Persian tooth: share a sloping cut between the initial forms,
    # and keep the high point inside each glyph's existing anchor zone.
    for wide in (False, True):
        ext = ".wide" if wide else ""
        name = "uni066E.init" + ext
        x = width(name) - 49 + 8 * b
        add(
            name,
            f"""M -8 {lo} V {hi} H 3 Q {x-118} {hi} {x-45-21*b} {135+43*b}
            Q {x-72-23*b} {203+36*b} {x-128-42*b} {262+24*b}
            L {x-79-18*b} {366+35*b} Q {x-76-18*b} {372+35*b} {x-72-18*b} {366+35*b}
            Q {x} {245+48*b} {x} {161+31*b}
            Q {x} {lo} 12 {lo} Z""",
        )
        name = "uni066E.medi" + ext
        x = width(name) // 2
        add(
            name,
            f"""M -8 {lo} V {hi} H 5 Q {x-84} {hi} {x-48-13*b} {115+41*b}
            Q {x-25-10*b} {145+47*b} {x-2-9*b} {222+38*b}
            L {x+44+13*b} {213+39*b}
            Q {x+39+16*b} {149+42*b} {x+27+17*b} {120+42*b}
            Q {x+65+8*b} {hi} {width(name)} {hi} {exit_at(name)}
            Q {x+67} {lo} {x+2} {55+lo} Q {x-40} {lo} 9 {lo} Z""",
        )
    for final in (False, True):
        name = "uni066E" + (".fina" if final else "")
        x = width(name) - 52
        beh = f"""M 313 {lo} Q {60-9*b} {lo} {60-9*b} {148+17*b}
            Q {60-9*b} {209+12*b} {107-1*b} {295+18*b}
            L {142+9*b} {278+21*b}
            Q {108+12*b} {216+23*b} {108+12*b} {175+29*b}
            Q {108+12*b} {hi} 327 {hi}
            Q {550+7*b} {hi} {x-44-22*b} {150+40*b}"""
        if final:
            beh += f""" Q {x-28-15*b} {167+43*b} {x-13-15*b} {228+47*b} L {x+30+8*b} {218+47*b}
                Q {x+28+11*b} {155+39*b} {x+15+11*b} {121+40*b}
                Q {x+38} {hi} {x+50} {hi} {exit_at(name)}
                Q {x+4} {lo} {x-25} {61+lo}"""
        else:
            beh += f""" Q {x-67-35*b} {226+31*b} {x-121-41*b} {291+19*b}
                 L {x-74-11*b} {399+21*b} Q {x} {278+27*b} {x} {185+31*b}
                 Q {x} {128+20*b} {x-37} {85+lo}"""
        beh += f" Q 537 {lo} 313 {lo} Z"
        add(name, beh)

    # Heh has an open, oblique Persian descender when it is medial.
    # The upper counter is the only enclosed area in this form.
    name = "uni0647.medi"
    add(
        name,
        f"""M -8 {lo} V {hi} H {59-15*b}
          Q {66-21*b} {256+30*b} {222-2*b} {411+37*b}
          L {257+11*b} {398+33*b}
          Q {321+17*b} {254+43*b} {321+17*b} {190+32*b}
          Q {321+17*b} {128+34*b} {260+25*b} {hi}
          {exit_at(name)}
          H {131+3*b} Q {166+1*b} {-102+27*b} {343+12*b} {-169+35*b}
          L {328+14*b} {-247+8*b}
          Q {103-16*b} {-177+16*b} {62-14*b} {lo} Z
          M {109+4*b} {hi+1}
          Q {209-8*b} {hi+8} {270-17*b} {169+21*b}
          Q {247-6*b} {257-12*b} {218-3*b} {306-18*b}
          Q {132+12*b} {209+12*b} {109+4*b} {hi+1} Z""",
    )
    name = "uni0647.fina"
    add(
        name,
        f"""M {width(name)+10} {lo} Q {350-15*b} {lo} {316-10*b} {85+19*b}
        L {279-16*b} {44+2*b}
        Q {64-7*b} {60+lo} {64-7*b} {154+25*b}
        Q {64-7*b} {244+41*b} {261-10*b} {338+24*b}
        L {258-14*b} {378+21*b} L {331+14*b} {442+24*b}
        L {355+23*b} {153+41*b}
        Q {361+24*b} {hi} {width(name)-2} {hi} L {width(name)+10} {hi} Z
        M {303-22*b} {128+34*b}
        L {271-14*b} {273-10*b}
        Q {167+11*b} {235+6*b} {117+19*b} {181+23*b}
        Q {175+8*b} {141+35*b} {303-22*b} {128+34*b} Z""",
    )
    add(
        "uni06D5",
        f"""M {185+6*b} {-5+lo}
        Q {55-6*b} {-5+lo} {55-6*b} {127+24*b}
        Q {55-6*b} {216+23*b} {160-3*b} {330+23*b}
        L {144-10*b} {343+21*b} L {179-4*b} {424+38*b}
        Q {366+19*b} {305+34*b} {366+19*b} {169+16*b}
        Q {366+19*b} {-5+lo} {185+6*b} {-5+lo} Z
        M {194+6*b} {hi} Q {269+6*b} {hi} {318+3*b} {128+28*b}
        Q {296+3*b} {213+12*b} {191+6*b} {294-3*b}
        Q {102+18*b} {205+7*b} {102+18*b} {158+19*b}
        Q {102+18*b} {hi} {194+6*b} {hi} Z""",
    )

    # A compact meem head with a counter that stays open in Bold.
    add(
        "uni0645",
        f"""M {93-11*b} {-304-8*b}
        Q {88-10*b} {-154-13*b} {64-12*b} {-9-5*b}
        Q {47-12*b} {87+20*b} {149-11*b} {121+25*b}
        Q {161-4*b} {248+39*b} {242-5*b} {361+39*b}
        Q {339+35*b} {322+42*b} {428+21*b} {199+40*b}
        Q {464+21*b} {151+38*b} {408+24*b} {59+lo}
        Q {223+32*b} {66+lo} {113+12*b} {10+lo}
        Q {145+13*b} {-139+lo} {147+27*b} {-245-3*b}
        L {100-11*b} {-304-8*b} Z
        M {193+6*b} {139+29*b}
        Q {292+7*b} {156+33*b} {384-4*b} {146+33*b}
        Q {314-10*b} {248+5*b} {236+7*b} {274-2*b}
        Q {202+13*b} {220+11*b} {193+6*b} {139+29*b} Z""",
    )
    name = "uni0645.fina"
    add(
        name,
        f"""M {91-10*b} {-304-8*b}
        Q {84-12*b} {-148+1*b} {63-15*b} {1+lo}
        Q {54-13*b} {69+22*b} {105-10*b} {106+21*b}
        Q {124-5*b} {123+34*b} {177-8*b} {144+38*b}
        Q {258-11*b} {346+34*b} {335+2*b} {346+34*b}
        Q {409+26*b} {346+34*b} {458+34*b} {142+48*b}
        Q {474+27*b} {hi} {width(name)} {hi} {exit_at(name)}
        Q {495+24*b} {lo} {456+17*b} {41+lo}
        L {422+13*b} {-6+lo}
        Q {274-9*b} {2+lo} {174-13*b} {65+lo}
        Q {130+5*b} {57+lo} {115+8*b} {32+lo}
        Q {145+13*b} {-157+lo} {147+27*b} {-245-3*b}
        L {98-10*b} {-304-8*b} Z
        M {223+6*b} {144+29*b}
        Q {309+2*b} {100+45*b} {417-2*b} {86+42*b}
        Q {373-7*b} {258+6*b} {319-1*b} {258+6*b}
        Q {281+5*b} {258+6*b} {223+6*b} {144+29*b} Z""",
    )

    # Two distinct dal profiles keep the right join low in the final.
    add(
        "uni062F",
        f"""M {129+3*b} {lo}
        Q {34-1*b} {lo} {34-1*b} {61+lo}
        L {48-1*b} {172+22*b} L {82+9*b} {164+21*b}
        Q {80+6*b} {hi} {155+3*b} {hi}
        Q 255 {hi} {326-3*b} {112+41*b}
        Q {311-11*b} {246+24*b} {139-24*b} {324+13*b}
        L {162-12*b} {424+27*b}
        Q {368+23*b} {316+43*b} {368+23*b} {154+26*b}
        Q {368+23*b} {74+13*b} {342+21*b} {46+lo}
        Q 255 {lo} {129+3*b} {lo} Z""",
    )
    name = "uni062F.fina"
    add(
        name,
        f"""M 134 {lo}
        Q 34 {lo} 34 {59+lo} L {45-1*b} {153+31*b} L {80+6*b} {146+30*b}
        Q {83+9*b} {hi} {149+13*b} {hi}
        Q {229+3*b} {hi} {318+4*b} {116+36*b}
        Q {261-9*b} {249+34*b} {180-20*b} {320+16*b}
        L {218-10*b} {414+34*b}
        Q {288+3*b} {355+27*b} {364+22*b} {179+38*b}
        Q {412+18*b} {hi} {width(name)} {hi} {exit_at(name)}
        Q {412+20*b} {lo} {354+11*b} {58+lo}
        Q {265+4*b} {lo} 134 {lo} Z""",
    )

    # A straight double-stroke on gaf. GPOS places the upper stroke
    # independently for the four forms, including the Farsi alternates.
    for index, name in enumerate(
        ("uni0643.init", "uni0643.medi", "uni06A9", "uni06A9.fina")
    ):
        join = index % 2
        offset = 0 if index < 2 else 300
        end = width(name)
        arm = offset + 380 + 26 * b + join * 28
        x = offset + 6 + 9 * b
        if index < 2:
            path = f"""M 0 {lo} H -8 V {hi} H 2 Q 168 {hi} {283-9*b} {144+33*b}"""
        else:
            path = f"""M 304 {lo} Q {59-4*b} {lo} {59-4*b} {132+22*b}
                 Q {59-4*b} {182+19*b} {91+2*b} {241+30*b}
                 L {127+13*b} {224+22*b} Q {107+12*b} {193+19*b} {107+12*b} {149+32*b}
                 Q {107+12*b} {hi} 315 {hi} Q 468 {hi} {583-9*b} {144+33*b}"""
        path += f""" Q {offset+229-21*b} {241+4*b} {x} {361-6*b}
            L {x+17} {472+29*b}
            L {arm} {651+36*b} Q {arm+9} {657+36*b} {arm+6} {646+36*b}
            L {arm-28-10*b} {563+7*b}
            L {x+72+14*b} {416+3*b}
            Q {offset+330+18*b} {285+30*b} {offset+330+18*b} {149+30*b}"""
        if join:
            path += f""" Q {offset+376+10*b} {hi} {end} {hi} {exit_at(name)}
                Q {offset+372+13*b} {lo} {offset+305+7*b} {75+lo}"""
        else:
            path += f""" Q {offset+330+18*b} {100+lo} {offset+295+15*b} {72+lo}"""
        path += f""" Q {offset+211+12*b} {lo} {offset+(4 if index>=2 else 0)} {lo} Z"""
        add(name, path)
    add(
        "gafsarkashabovear",
        f"""M {42-28*b} {757-11*b} L {59-27*b} {807+5*b}
        L {418-10*b} {980+5*b} L {396-18*b} {926-13*b} Z""",
    )

    # Slightly eased lozenges. Extra white between horizontal pairs
    # keeps them separate in low resolution screens and in print.
    def lozenge(x, y, r):
        return f"""M {x-5} {y-r+5} L {x-r+4} {y-5}
            Q {x-r-1} {y} {x-r+4} {y+5}
            L {x-3} {y+r-5} Q {x+1} {y+r} {x+6} {y+r-5}
            L {x+r-4} {y+5} Q {x+r+1} {y} {x+r-4} {y-5}
            L {x+5} {y-r+5} Q {x} {y-r} {x-5} {y-r+5} Z"""

    add("dotabovear", lozenge(68 + 6 * b, 817 - 1 * b, 64 + 13 * b))
    add(
        "twodotshorizontalabovear",
        lozenge(65 - 2 * b, 811 - 4 * b, 59 + 8 * b)
        + lozenge(204 - 1 * b, 817 - 4 * b, 59 + 8 * b),
    )
    for index, form in enumerate(["up", "down"]):
        y = 805 - 3 * b if not index else 890 - 2 * b
        top = 896 - 1 * b if not index else 800 - 4 * b
        r = 54 + 8 * b
        add(
            "threedots" + form + "abovear",
            lozenge(61 + 3 * b, y, r)
            + lozenge(193 + 9 * b, y + 4, r)
            + lozenge(127 + 6 * b, top, r),
        )

    # Persian figures. The fixed advances and their proportional
    # alternates share the same outlines, including the open zero.
    x = 157 + 22 * b
    r = 117 + 15 * b
    s = 46 - 3 * b
    add(
        "uni0660.lf",
        f"""M {x} {256-r}
        Q {x-r} {256-r} {x-r} 256 Q {x-r} {256+r} {x} {256+r}
        Q {x+r} {256+r} {x+r} 256 Q {x+r} {256-r} {x} {256-r} Z
        M {x} {256-s} Q {x+s} {256-s} {x+s} 256
        Q {x+s} {256+s} {x} {256+s} Q {x-s} {256+s} {x-s} 256
        Q {x-s} {256-s} {x} {256-s} Z""",
    )
    add(
        "uni0661.lf",
        f"""M {183-12*b} {-3+lo}
        Q {184-9*b} {248-4*b} {55-2*b} {478+17*b}
        L {105+14*b} {574+21*b}
        Q {237+32*b} {355+23*b} {231+31*b} {46+15*b} Z""",
    )

    def digit_start(x):
        return f"""M {x+111-9*b} {lo}
          Q {x+107-12*b} {266+28*b} {x-9*b} {479+12*b}
          L {x+50+4*b} {574+21*b} Q {x+83+18*b} {522+17*b} {x+105+23*b} {467+12*b}"""

    def digit_end(x):
        return f"""Q {x+168+47*b} {194+b} {x+158+25*b} {42+9*b} Z"""

    for name in ("uni0662", "uni0662.lf"):
        x = 60 if name == "uni0662" else 43
        add(
            name,
            digit_start(x) + f"""
           Q {x+139+20*b} {432+4*b} {x+209+16*b} {432+4*b}
           Q {x+278+24*b} {432+4*b} {x+295+27*b} {568+23*b}
           L {x+336+37*b} {552+26*b}
           Q {x+328+34*b} {344-25*b} {x+214+16*b} {344-25*b}
           Q {x+182+17*b} {344-25*b} {x+139+30*b} {360-25*b}""" + digit_end(x),
        )
    x = 78
    add(
        "uni0663.lf",
        digit_start(x) + f"""
        Q {x+131+15*b} {435+5*b} {x+162+13*b} {435+5*b}
        Q {x+216+2*b} {435+5*b} {x+209+1*b} {554+18*b}
        L {x+247+9*b} {570+17*b}
        L {x+257+17*b} {466+11*b}
        Q {x+274+20*b} {456+14*b} {x+289+18*b} {456+14*b}
        Q {x+338+10*b} {456+14*b} {x+326+14*b} {574+22*b}
        L {x+367+27*b} {566+22*b}
        Q {x+385+33*b} {372-12*b} {x+290+19*b} {372-12*b}
        Q {x+265+19*b} {372-12*b} {x+239+14*b} {391-11*b}
        Q {x+212+17*b} {327-30*b} {x+139+32*b} {353-31*b}""" + digit_end(x),
    )
    add(
        "uni06F4.lf",
        digit_start(x) + f"""
        Q 217 {434+7*b} {260+8*b} {423-3*b}
        Q {223+2*b} 450 {223+2*b} {481+12*b}
        Q {223+2*b} {578+27*b} {329+18*b} {578+27*b}
        Q {388+22*b} {578+27*b} {436+35*b} {510+12*b}
        L {399+28*b} {476+11*b}
        Q {345+24*b} {525+11*b} {271+26*b} {482+8*b}
        Q {309+18*b} {373-7*b} {441+32*b} {447-2*b}
        L {451+31*b} {380-19*b}
        Q {361+15*b} {312-20*b} {x+139+33*b} {353-30*b}""" + digit_end(x),
    )
    add(
        "uni06F5.lf",
        f"""M {143+5*b} {lo-3}
        Q {40-5*b} {lo-3} {40-5*b} {157+12*b}
        Q {40-5*b} {308+34*b} {172+4*b} {470+30*b}
        L {160-3*b} {490+29*b} L {192+6*b} {587+32*b}
        Q {411+28*b} {374+23*b} {411+28*b} {175+7*b}
        Q {411+28*b} {lo-3} {308+18*b} {lo-3}
        Q {267+12*b} {lo-3} {227+10*b} {49+10*b}
        Q {193+9*b} {lo-3} {143+5*b} {lo-3} Z
        M {152+14*b} {hi+5}
        Q {203+13*b} {hi+5} {210+6*b} {169+21*b}
        L {244+15*b} {176+28*b}
        Q {251+11*b} {hi+5} {300+9*b} {hi+5}
        Q {369+5*b} {hi+5} {369+5*b} {164+37*b}
        Q {369+5*b} {257+9*b} {206+13*b} {434-8*b}
        Q {86+18*b} {269-3*b} {86+18*b} {162+38*b}
        Q {86+18*b} {hi+5} {152+14*b} {hi+5} Z""",
    )
    add(
        "uni06F6.lf",
        f"""M {89+5*b} {lo-4} L {56-8*b} {47+lo}
        Q {112-7*b} {164+3*b} {200-8*b} {266+11*b}
        Q {57-5*b} {291+7*b} {57-5*b} {405+5*b}
        Q {57-5*b} {577+25*b} {222+9*b} {577+25*b}
        Q {305+9*b} {577+25*b} {367+17*b} {499+22*b}
        L {343+15*b} {460+10*b}
        Q {201+4*b} {518-1*b} {112+18*b} {439-2*b}
        Q {135+21*b} {355-14*b} {278+2*b} {341-15*b}
        L {405+15*b} {414-5*b}
        L {413+19*b} {325-20*b}
        Q {212+30*b} {201-6*b} {89+5*b} {lo-4} Z""",
    )
    seven = f"""M {196+12*b} {lo}
        Q {139+3*b} {258+10*b} {19+1*b} {476+13*b}
        L {65+7*b} {577+23*b}
        Q {172+17*b} {409+25*b} {220+20*b} {172+44*b}
        Q {266+14*b} 395 {372+30*b} {577+23*b}
        L {416+47*b} {482+12*b}
        Q {301+40*b} {258+10*b} {242+32*b} {lo} Z"""
    add("uni0667.lf", seven)
    # Rotating the construction keeps the two V-shaped numerals balanced.
    import re

    it = iter(int(v) for v in re.findall(r"-?\d+", seven))
    values = iter(
        n for x, y in zip(it, it) for n in (436 + 49 * b - x, 577 + 32 * b - y)
    )
    add("uni0668.lf", re.sub(r"-?\d+", lambda _: str(next(values)), seven))
    for name in ("uni0669", "uni0669.lf"):
        x = 0 if name == "uni0669" else -14
        add(
            name,
            f"""M {x+349+23*b} {-4+lo}
            Q {x+287+15*b} {94+lo} {x+266+4*b} {292-18*b}
            Q {x+220+5*b} {274-25*b} {x+174+6*b} {274-25*b}
            Q {x+54+2*b} {274-25*b} {x+54+2*b} {410+9*b}
            Q {x+54+2*b} {582+23*b} {x+210+10*b} {582+23*b}
            Q {x+308+28*b} {582+23*b} {x+324+38*b} {379+6*b}
            Q {x+337+45*b} {200+12*b} {x+402+41*b} {73+lo} Z
            M {x+206+13*b} {360+4*b}
            Q {x+233+5*b} {360+4*b} {x+272+5*b} {375+6*b}
            Q {x+240+3*b} {496-6*b} {x+179+15*b} {496-6*b}
            Q {x+127+19*b} {496-6*b} {x+100+21*b} {437-3*b}
            Q {x+109+16*b} {360+4*b} {x+206+13*b} {360+4*b} Z""",
        )
    # The madda fits inside an isolated alef even before another alef.
    add(
        "uni0653",
        f"""M {31-3*b} 742 L {15-2*b} 770
        Q 61 {826+9*b} 93 {826+9*b}
        Q 109 {826+9*b} 134 {817+9*b}
        Q 166 {804+9*b} 175 {804+9*b}
        Q 194 {804+9*b} {223+11*b} {830+8*b}
        L {241+8*b} {806+8*b}
        Q 208 {748-4*b} 168 {748-4*b}
        Q 151 {748-4*b} 127 {758-4*b}
        Q 106 {768-4*b} 90 {768-4*b} Q 70 {768-4*b} {31-3*b} 742 Z""",
    )

    # Shorten the right return on final ain to clear the dots in یع.
    # Preserve the parent's counters and joining stroke.
    from copy import deepcopy

    name = "uni0639.fina"
    g = deepcopy(font["glyf"][name])
    for i in range(53, 61):
        x, y = g.coordinates[i]
        g.coordinates[i] = (round(350 + (x - 350) * (0.77 - 0.16 * b)), y)
    glyphs[name] = g

    # Change only the reed tips of the four tah forms and lam-alef.
    # Their bowls, crossing curves and mark attachments stay intact.
    for name, i, end in [
        ("uni0637", 18, 25),
        ("uni0637.fina", 29, 36),
        ("uni0637.medi", 16, 23),
        ("uni0637.init", 15, 23),
        ("uni0644.init.rlig", 13, 20),
    ]:
        g = deepcopy(font["glyf"][name])
        left = g.coordinates[i][0]
        if name == "uni0644.init.rlig":
            g.coordinates[12] = (left + 3, 584)
        if name == "uni0637.fina" and not b:
            g.coordinates[12] = (135, 103)
            g.coordinates[13] = (138, 102)
        right, yEnd = g.coordinates[end]
        xTop = right - 9 * b - 5
        for j in range(i, i + 4):
            t = (j - i) / 3
            g.coordinates[j] = (
                round(left + (xTop - left) * t),
                round(602 + (cap - 602) * t),
            )
        for j in range(i + 4, end):
            t = (j - i - 3) / (end - i - 3)
            g.coordinates[j] = (
                round(xTop + (right - xTop) * t),
                round(cap + (yEnd - cap) * t),
            )
        glyphs[name] = g
    return glyphs
