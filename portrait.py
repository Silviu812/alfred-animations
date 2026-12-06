"""Build Alfred's default brass automaton and Stream Deck icon from geometry."""


import numpy as np
from PIL import Image, ImageDraw

HEAD = [(919,146),(940,146),(958,149),(977,155),(995,164),(1013,179),
        (1048,188),(1065,206),(1074,225),(1082,247),(1090,271),(1093,310),
        (1087,331),(1084,367),(1077,389),(1053,414),(1026,431),(1005,458),
        (978,477),(984,483),(984,491),(980,495),(985,502),(984,512),
        (980,517),(986,522),(996,526),(1000,537),(852,537),(856,528),
        (867,522),(866,514),(871,510),(866,504),(868,497),(872,493),
        (866,488),(869,480),(881,475),(857,454),(837,433),(827,425),
        (817,431),(809,425),(795,398),(798,384),(779,379),(773,363),
        (767,330),(767,309),(772,289),(775,276),(776,264),(784,243),
        (794,221),(805,198),(824,185),(845,178),(856,176),(876,161),(899,152)]


def curve(a, b, c, d):
    t = np.linspace(0, 1, 40)[:, None]
    points = ((1-t)**3*np.array(a) + 3*(1-t)**2*t*np.array(b)
              + 3*(1-t)*t*t*np.array(c) + t**3*np.array(d))
    return [tuple(map(round, pair)) for pair in points]


def portrait():
    width, height = 1280, 720
    image = Image.new("RGB", (width, height), "#151511")
    silhouette = Image.new("L", image.size)
    ImageDraw.Draw(silhouette).polygon(HEAD, fill=255)
    y, x = np.ogrid[:height, :width]
    light = np.clip(1 - ((x-878)/238)**2 - ((y-238)/350)**2, 0, 1)
    rim = np.exp(-((x-850+(y-300)*.09)/26)**2)
    colours = [(77,152,17),(63,146,19),(43,133,23)]
    enamel = np.stack([np.clip(base+gain*light+shine*rim, 0, 255)
                       for base, gain, shine in colours], axis=-1).astype("uint8")
    image.paste(Image.fromarray(enamel), mask=silhouette)
    p = ImageDraw.Draw(image)
    p.line(HEAD+[HEAD[0]], fill="#805932", width=3, joint="curve")
    for offset in range(0, 5):
        pts = curve((786+offset*5,272-offset*9), (802,222-offset*6),
                    (829,206-offset*6), (855+offset*5,197-offset*5))
        p.line(pts, fill="#665744", width=5)
        p.line([(px,py-2) for px,py in pts], fill="#d4c5a7", width=2)
    p.line((925,157,925,207), fill="#a68252", width=2)
    for y_pos in (169, 182, 195):
        p.ellipse((922,y_pos-3,928,y_pos+3), fill="#8f7148", outline="#eedbb3")
    p.arc((893,259,1037,337), 192, 337, fill="#77512c", width=7)
    p.arc((893,256,1037,334), 192, 337, fill="#d8b270", width=3)
    for cx, cy, rx, ry in ((891,295,47,49),(1030,298,36,43)):
        for shrink,colour in ((0,"#674820"),(3,"#c7994b"),(6,"#fee9af"),
                              (8,"#92703e"),(11,"#344a4a"),(14,"#c7dfce")):
            p.ellipse((cx-rx+shrink,cy-ry+shrink,cx+rx-shrink,cy+ry-shrink),fill=colour)
        p.ellipse((cx-18,cy-19,cx+13,cy+20), fill="#447a77", outline="#264f4d", width=2)
        p.ellipse((cx-9,cy-12,cx+7,cy+12), fill="#213330")
        p.ellipse((cx-8,cy-12,cx-1,cy-5),fill="#fffaf0")
        p.arc((cx-rx-5,cy-ry-12,cx+rx-4,cy+ry-23),215,297,fill="#716452",width=7)
    p.rounded_rectangle((940,345,969,368),radius=11,fill="#b29871",outline="#7e6745",width=2)
    p.line(curve((943,354),(945,347),(952,345),(957,345)),fill="#eeddba",width=3)
    for side in (-1,1):
        def point(x_distance,y_pos):
            return 953+side*x_distance, y_pos
        outer = curve(point(0,388),point(27,355),point(74,402),point(103,357))
        inner = curve(point(103,357),point(95,415),point(32,433),point(0,398))
        p.polygon(outer+inner, fill="#4e4e49", outline="#383c38")
        for i in range(3):
            ridge = curve(point(6,390+3*i),point(35,372+5*i),point(67,411+2*i),point(96,369+4*i))
            p.line(ridge,fill=["#c7c3b0","#9f9f90","#80837b"][i],width=2)
    p.line(curve((906,443),(931,461),(965,461),(989,444)),fill="#484e46",width=4)
    p.line(curve((912,447),(937,459),(958,459),(984,446)),fill="#cbdcc5",width=2)
    for y_pos in (486,499,512):
        p.rounded_rectangle((874,y_pos,978,y_pos+7),radius=3,fill="#846437",outline="#d9b976")
    p.line((860,532,993,532),fill="#e8c993",width=3)
    return image
