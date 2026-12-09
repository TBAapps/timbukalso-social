"""Small Histories 001, full video, sketch style. One long sheet of paper; a page ("station") per beat.
Usage:  python3 video.py sheet [t ...]     contact sheet of frames (default: the end of every page)
        python3 video.py render            full render (parallel) + audio
        python3 video.py part i n out.mp4  internal: render slice i of n"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, HERE + 'sketch'); sys.path.insert(0, HERE)
import sketch_test as K
from sketch_test import Sketch, Text, Stroke, circle, wavy, ease, W, H, FPS, GRAPH, RUST
from narration import SECTIONS
GAP, TAIL = 1.5, 5.0

# ---- narration timing: section offsets on the global clock
SEC = [json.load(open(HERE + f'audio/full/s{k}.json')) for k in range(1, 8)]
DUR = [float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', HERE + f'audio/full/s{k}.mp3'])) for k in range(1, 8)]
OFF = [0.0]
for d in DUR[:-1]: OFF.append(OFF[-1] + d + GAP)
END = OFF[-1] + DUR[-1] + TAIL


def q(sec, phrase, nth=0):
    t = SEC[sec - 1]['text']; i = -1
    for _ in range(nth + 1):
        i = t.index(phrase, i + 1)
    return OFF[sec - 1] + SEC[sec - 1]['starts'][i]


# ---- page builder
PAGES = []          # (start_time, [elements])


class Page:
    def __init__(self, t):
        self.t, self.i, self.E = t, len(PAGES), []
        self.x0 = self.i * W
        PAGES.append(self)

    def sk(self, name, t, x, w, y=None, dy=0):
        s = Sketch(name, self.x0 + x, 0, w, t, 0)
        s.y = (H - s.h) // 2 + dy if y is None else y
        self.E.append(s); return s

    def tx(self, s, t, x, y, size=64, col=GRAPH, dur=0.6):
        while True:                                   # never run off the right edge of the page
            e = Text(s, self.x0 + x, y, size, t, dur, col)
            if x + e.w <= 1850 or size <= 34: break
            size -= 2
        self.E.append(e); return e

    def line(self, pts, t, dur=0.35, col=RUST, width=7, seed=0, arrow=False):
        self.E.append(Stroke([(self.x0 + x, y) for x, y in pts], t, dur, width, col, seed + self.i * 7, arrow))

    def under(self, e, t, col=RUST, pad=0):
        self.line([(e.x - self.x0 + 8, e.y + e.h - 6 + pad), (e.x - self.x0 + e.w - 12, e.y + e.h - 14 + pad)], t, 0.35, col)

    def ring(self, x, y, r, t):
        self.line(circle(x, y, r), t, 0.5)


def build():
    R, Gp = RUST, GRAPH
    # ================= 1. THE SMELL =================
    p = Page(0)
    p.sk('moon', 0.5, 300, 620)
    e = p.tx('December 11, 1972', 0.25, 1000, 400, 104); p.under(e, 1.3, pad=10)
    p.tx('Apollo 17', 1.6, 1010, 590, 60, R)

    p = Page(q(1, 'Two men'))
    v = p.sk('valley', q(1, 'Two men') + 0.2, 40, 1260, y=150)
    p.ring(40 + 0.507 * 1260, 150 + 0.589 * 703, 92, q(1, 'Taurus'))
    p.line([(560, 920), (630, 860), (676, 672)], q(1, 'Taurus') + 0.5, 0.4, arrow=True)
    p.tx('Taurus-Littrow valley', q(1, 'Taurus') + 0.3, 130, 900, 72)
    p.sk('geologist', q(1, 'One of them') + 0.3, 1370, 470, y=250)
    p.tx('Jack Schmitt', q(1, 'Jack Schmitt'), 1340, 130, 84)
    e = p.tx('geologist', q(1, 'geologist'), 1470, 900, 72, R)

    p = Page(q(1, 'Seven hours'))
    p.sk('lm', q(1, 'Seven hours') + 0.3, 150, 800, y=130)
    p.tx('7 hours later', q(1, 'Seven hours') + 0.1, 990, 110, 76)
    p.sk('closet', q(1, 'lander the size') + 0.4, 1330, 440, y=300)
    p.line(wavy(1090, 560, 130, 12, 2), q(1, 'size of a closet'), 0.3); p.line(wavy(1090, 610, 130, 12, 2), q(1, 'size of a closet') + 0.3, 0.3, seed=1)
    p.tx('about the size of a closet', q(1, 'size of a closet') + 0.2, 1000, 930, 62)
    p.ring(150 + 0.47 * 800, 130 + 0.47 * 800, 84, q(1, 'He seals'))
    p.tx('hatch sealed', q(1, 'He seals') + 0.3, 60, 60, 64, R)
    for i in range(3): p.line(wavy(800, 250 + 50 * i, 150, 10, 3), q(1, 'The cabin fills') + 0.3 * i, 0.35, seed=i)
    p.tx('air', q(1, 'The cabin fills') + 0.5, 965, 255, 70, R)

    p = Page(q(1, 'He takes off'))
    p.sk('helmet-a', q(1, 'He takes off') + 0.2, 60, 1120)
    p.tx('the smell', q(1, 'And the smell'), 1230, 330, 120, R)
    e = p.tx('hits him.', q(1, 'hits him'), 1240, 500, 104, R)
    p.tx('nobody ever mistakes it', q(1, 'A smell nobody'), 1240, 700, 54)

    p = Page(q(1, '"Smells like'))
    p.tx('Jack Schmitt, on the radio:', q(1, '"Smells like') - 0.3, 180, 190, 56, dur=0.4)
    e = p.tx('"Smells like gunpowder,', q(1, '"Smells like'), 160, 300, 100)
    p.tx('just like the boys said."', q(1, 'just like the boys'), 170, 465, 80)
    p.sk('gunpowder', q(1, 'Gunpowder. In') + 0.3, 1320, 520, y=480)
    p.line([(700, 450), (1265, 440)], q(1, 'Gunpowder. In') + 0.1)
    p.tx('no air', q(1, 'no air,'), 180, 650, 66, dur=0.4); p.tx('no fire', q(1, 'no fire,'), 480, 650, 66, dur=0.4)
    p.tx('nothing has ever burned', q(1, 'where nothing'), 180, 770, 66, R)

    p = Page(q(1, 'A few minutes later'))
    p.sk('houston', q(1, 'Down in Houston') + 0.3, 90, 1000)
    p.tx('a few minutes later:', q(1, 'A few minutes later') + 0.1, 1150, 120, 54)
    p.tx('nose swells up', q(1, 'his nose'), 1150, 215, 70)
    p.tx('voice goes thick', q(1, 'his voice'), 1150, 315, 70)
    p.tx('hay fever', q(1, 'has hay fever'), 1140, 520, 128)
    e = p.tx('on the Moon', q(1, 'On the Moon. Whatever'), 1150, 710, 92, R); p.under(e, q(1, 'On the Moon. Whatever') + 0.6, pad=6)

    p = Page(q(1, 'Whatever he carried'))
    p.sk('boots', q(1, 'Whatever he carried') + 0.3, 420, 1050)
    p.tx('whatever he carried in,', q(1, 'Whatever he carried') + 0.2, 330, 60, 62)
    p.tx('he is now breathing', q(1, 'he is now breathing'), 1130, 60, 62, R)

    p = Page(q(1, 'And here is the strange'))
    p.tx('the strange part', q(1, 'And here is the strange') + 0.5, 120, 90, 76, R)
    p.sk('vault', q(1, 'Today,') + 0.3, 80, 960, y=225)
    p.tx('hundreds of pounds', q(1, 'hundreds of pounds'), 1110, 200, 64)
    p.tx('in a vault in Houston', q(1, 'sit in a vault'), 1110, 290, 56)
    p.sk('container', q(1, 'Open a container') + 0.2, 1150, 600, y=400)
    p.tx('smells like nothing', q(1, 'it smells like nothing'), 1170, 850, 70, R)

    p = Page(q(1, 'So what did'))
    p.sk('moon', q(1, 'So what did') + 0.3, 170, 580)
    p.tx('What did those men smell?', q(1, 'So what did') + 0.2, 850, 270, 70)
    p.tx('Where did the smell go?', q(1, 'Where did the smell'), 850, 430, 70)
    p.tx('What was that dust doing', q(1, 'And what was'), 850, 590, 70, R)
    p.tx('to the men who breathed it?', q(1, 'to the men who') - 0.2, 850, 690, 70, R)

    # ================= 2. THE BOYS =================
    p = Page(q(2, 'Start with'))
    p.sk('crews', q(2, 'Start with') + 0.3, 100, 1000)
    p.tx('"the boys"', q(2, '"the boys."'), 1180, 300, 120)
    p.tx('Schmitt was the last crew.', q(2, 'Schmitt was the last'), 1180, 500, 56)
    p.tx('He had been warned.', q(2, 'he had been warned'), 1180, 590, 62, R)

    p = Page(q(2, 'Three years earlier'))
    p.sk('ladder', q(2, 'Buzz Aldrin') - 0.3, 90, 1050)
    p.tx('three years earlier', q(2, 'Three years earlier') + 0.1, 1220, 180, 58)
    p.tx('1969', q(2, 'very first landing'), 1210, 270, 150)
    p.tx('the first landing', q(2, 'very first landing') + 0.5, 1220, 470, 62)
    e = p.tx('Buzz Aldrin', q(2, 'Buzz Aldrin'), 1220, 600, 84, R)
    p.tx('grey dust all over his suit', q(2, 'grey dust all over'), 1220, 740, 50)

    p = Page(q(2, 'Before the flight'))
    p.tx('the worry', q(2, 'raised a worry') - 0.2, 160, 110, 92, R)
    p.sk('powder', q(2, 'This dust') + 0.2, 80, 900, dy=60)
    p.tx('this dust has never touched oxygen', q(2, 'This dust had never'), 950, 250, 52)
    p.tx('smolder?', q(2, 'It might smolder'), 1020, 400, 92)
    p.tx('catch fire?', q(2, 'It might catch fire'), 1020, 540, 92, R)
    p.tx('the plan: open the hatch,', q(2, 'The plan, if it did'), 960, 740, 56)
    p.tx('throw it out', q(2, 'throw it out'), 960, 830, 56)

    p = Page(q(2, 'So Aldrin let'))
    p.sk('ashes', q(2, 'He said it was like') + 0.2, 90, 1020)
    p.tx('He let the air in...', q(2, 'So Aldrin let') + 0.1, 1200, 170, 58)
    p.tx('Nothing happened.', q(2, 'Nothing happened'), 1190, 300, 84)
    p.tx('Except the smell.', q(2, 'Except the smell'), 1190, 430, 84, R)
    p.tx('Aldrin: like fireplace ashes', q(2, 'like the ashes'), 1200, 640, 52)
    p.tx('after water is sprinkled on them', q(2, 'after you sprinkle'), 1200, 720, 46)

    p = Page(q(2, 'After that, every crew'))
    p.sk('glove', q(2, 'After that, every crew') + 0.3, 1040, 820)
    p.tx('every crew smelled it', q(2, 'After that, every crew') + 0.2, 150, 110, 66)
    p.tx('Charlie Duke, Apollo 16:', q(2, 'On Apollo 16'), 150, 260, 54)
    p.tx('"Houston, the lunar dust', q(2, '"Houston, the lunar'), 140, 350, 78)
    e = p.tx('smells like gunpowder."', q(2, 'smells like gunpowder'), 150, 470, 78); p.under(e, q(2, 'smells like gunpowder') + 0.7)
    p.tx('John Young tasted it:', q(2, 'His commander, John Young'), 150, 680, 54)
    p.tx('"not half bad"', q(2, '"not half bad."'), 150, 770, 84, R)

    p = Page(q(2, 'And on the last mission'))
    p.sk('rifle', q(2, 'fired a carbine') - 0.4, 60, 1000)
    p.tx('Gene Cernan, Apollo 17:', q(2, 'Gene Cernan'), 1130, 130, 54)
    p.tx('like someone fired', q(2, 'smelled like someone'), 1130, 220, 74)
    p.tx('a carbine in the cabin', q(2, 'fired a carbine'), 1130, 320, 74)
    p.tx('they had all handled guns', q(2, 'they had all handled'), 1130, 510, 58)
    p.tx('they knew that smell', q(2, 'They knew that smell'), 1130, 600, 58)
    p.tx('one problem:', q(2, 'There was only one problem'), 1130, 760, 62)
    p.tx("It couldn't.", q(2, "It couldn't"), 1380, 850, 100, R)

    # ================= 3. NOTHING LIKE GUNPOWDER =================
    p = Page(q(3, 'Gunpowder smells'))
    p.tx("what's in gunpowder", q(3, 'Gunpowder smells') + 0.2, 160, 90, 76)
    p.sk('piles', q(3, 'Old black powder') + 0.2, 60, 1150, dy=-60)
    p.tx('saltpeter', q(3, 'saltpeter'), 150, 560, 58, dur=0.4); p.tx('charcoal', q(3, 'charcoal'), 540, 560, 58, dur=0.4); p.tx('sulfur', q(3, 'sulfur'), 930, 560, 58, dur=0.4)
    p.tx('modern powder:', q(3, 'Modern powder'), 160, 700, 52)
    p.tx('nitrocellulose + nitroglycerin', q(3, 'nitrocellulose'), 160, 780, 58)
    p.tx('Moon dust:', q(3, 'Moon dust has none'), 1270, 300, 70)
    p.tx('none of these', q(3, 'has none of those'), 1270, 400, 84, R)
    p.tx('almost half', q(3, 'Almost half'), 1270, 600, 70)
    p.tx('glass', q(3, 'is glass'), 1270, 690, 150, R)

    p = Page(q(3, 'Here is how'))
    p.sk('impact', q(3, 'The Moon has no air') + 0.2, 80, 1080)
    p.tx('how it got that way', q(3, 'Here is how') + 0.1, 1220, 130, 60)
    p.tx('no air to slow anything', q(3, 'no air to slow'), 1220, 260, 54)
    p.tx('billions of years', q(3, 'billions of years'), 1210, 370, 84, R)
    p.tx('melts rock to glass', q(3, 'melts a little rock'), 1220, 560, 58)
    p.tx('smashes it to powder', q(3, 'smashes it'), 1220, 650, 58)
    p.tx('again...', q(3, 'Then another hits'), 1220, 790, 58); p.tx('and again', q(3, 'And another'), 1450, 790, 58)

    p = Page(q(3, 'On Earth, wind'))
    p.sk('pebbles', q(3, 'On Earth, wind') + 0.3, 40, 860, dy=30)
    p.tx('Earth', q(3, 'On Earth, wind') + 0.1, 330, 110, 96)
    p.tx('worn smooth', q(3, 'round those grains'), 300, 880, 62)
    p.sk('shards', q(3, 'On the Moon, there is no wind') + 0.3, 1010, 860, dy=30)
    p.tx('Moon', q(3, 'On the Moon, there is no wind') + 0.1, 1330, 110, 96)
    p.tx('sharp as the day it broke', q(3, 'exactly as sharp'), 1120, 880, 62, R)

    p = Page(q(3, 'Hold a match'))
    p.sk('match', q(3, 'Hold a match') + 0.2, 80, 1000)
    p.tx('hold a match to it:', q(3, 'Hold a match') + 0.1, 1160, 150, 58)
    p.tx('nothing', q(3, 'nothing happens'), 1150, 240, 130)
    p.tx('crushed rock + broken glass', q(3, 'crushed rock'), 1160, 460, 54)
    p.tx('So why would broken glass', q(3, 'So why would'), 1160, 650, 60, R)
    p.tx('smell like a gunshot?', q(3, 'smell like a gunshot'), 1160, 740, 72, R)

    # ================= 4. THREE GUESSES =================
    p = Page(q(4, 'Nobody has proved'))
    p.tx('Nobody has proved the answer.', q(4, 'Nobody has proved') + 0.1, 300, 260, 76)
    p.tx('three good guesses', q(4, 'three good guesses'), 300, 430, 120, R)
    p.tx('all start in the same place:', q(4, 'they all start'), 300, 650, 58)
    p.tx('that dust had never met air', q(4, 'that dust had never met air'), 300, 740, 70)

    p = Page(q(4, 'Guess one'))
    p.tx('1', q(4, 'Guess one'), 150, 60, 190, R, dur=0.3)
    p.tx('first rain on a desert', q(4, 'Think of a desert'), 330, 120, 76)
    p.sk('desert', q(4, 'Think of a desert') + 0.3, 80, 1000, dy=90)
    p.tx('dry ground: no smell', q(4, 'Dry ground smells'), 1180, 330, 56)
    p.tx('until it rains', q(4, 'until the first rain'), 1180, 420, 68, R)
    p.tx('the Moon:', q(4, 'The Moon is a desert'), 1180, 600, 56)
    p.tx('a desert 4 billion years old', q(4, 'four billion years'), 1180, 680, 52)
    p.tx('cabin air = its first rain', q(4, 'The damp air'), 1180, 790, 52, R)

    p = Page(q(4, 'Guess two'))
    p.tx('2', q(4, 'Guess two'), 150, 60, 190, R, dur=0.3)
    p.tx('the Sun', q(4, 'The Sun blows'), 330, 120, 76)
    p.sk('sun', q(4, 'The Sun blows') + 0.3, 120, 1150, dy=60)
    p.tx('a thin stream of particles, all day', q(4, 'thin stream'), 520, 330, 46)
    p.tx('the dust soaks them up', q(4, 'the dust soaks'), 1300, 760, 46)
    p.tx('warm it in a cabin: it lets them go', q(4, 'Warm that dust'), 330, 900, 50)
    p.tx('smelling the Sun?', q(4, 'smelling the Sun'), 1250, 890, 70, R)

    p = Page(q(4, 'Guess three'))
    p.tx('3', q(4, 'Guess three'), 150, 60, 190, R, dur=0.3)
    p.tx('broken bonds', q(4, 'broken chemical bonds') - 0.2, 330, 120, 76)
    p.tx("(Schmitt's own guess)", q(4, 'Schmitt himself believes') - 0.3, 900, 140, 48)
    p.sk('rock', q(4, 'When rock is smashed'), 60, 900, dy=70)
    p.tx('loose ends on every surface', q(4, 'loose ends looking'), 1050, 330, 54)
    p.tx('in vacuum: nothing to grab', q(4, 'In the vacuum'), 1050, 430, 54)
    p.tx('hatch closes, oxygen comes in', q(4, 'Then the hatch closes'), 1050, 580, 52)
    p.tx('everything reacts at once', q(4, 'reacts at once') - 0.4, 1050, 670, 62, R)
    p.tx('air in  to  "gunpowder":  7 minutes', q(4, 'almost exactly seven'), 1050, 840, 48)

    p = Page(q(4, 'A gun that has just'))
    p.sk('gunpowder', q(4, 'A gun that has just') + 0.3, 120, 560, dy=-40)
    p.tx('freshly broken,', q(4, 'freshly broken'), 800, 180, 76)
    p.tx('still reacting', q(4, 'still reacting'), 800, 290, 76, R)
    p.tx('The dust did not contain gunpowder.', q(4, 'The dust did not contain'), 800, 470, 54)
    p.tx('It was doing what gunpowder does', q(4, 'It was doing what'), 800, 560, 58)
    p.tx('inside their noses', q(4, 'inside their noses'), 800, 650, 58, R)
    p.tx('explains the hay fever', q(4, 'Which would explain'), 800, 810, 54)
    p.tx('...and the vault', q(4, 'And it explains the vault'), 1330, 895, 60, R)

    # ================= 5. WHERE THE SMELL WENT =================
    p = Page(q(5, 'NASA knew'))
    p.sk('rockbox', q(5, 'So the crews packed') + 0.2, 80, 1000)
    p.tx('NASA knew it would change in air', q(5, 'NASA knew') + 0.1, 1150, 140, 46)
    p.tx('packed on the Moon,', q(5, 'packed their samples'), 1150, 260, 58)
    p.tx('in the vacuum', q(5, 'in the vacuum'), 1150, 340, 58)
    p.tx('sealed metal boxes', q(5, 'sealed metal boxes'), 1150, 450, 64)
    p.tx('several leaked', q(5, 'Several of the boxes'), 1140, 620, 96, R)
    p.tx('dust got into the seals', q(5, 'got into the seals') - 0.5, 1150, 780, 56)

    p = Page(q(5, 'And every sample'))
    p.sk('labman', q(5, 'A scientist at the sample lab') - 0.2, 90, 960)
    p.tx('every opened sample has met', q(5, 'And every sample') + 0.2, 1130, 130, 50)
    p.tx('air', q(5, 'has met air'), 1130, 220, 70, dur=0.3); p.tx('moisture', q(5, 'or moisture'), 1290, 220, 70, dur=0.4); p.tx('time', q(5, 'simply time'), 1620, 220, 70, dur=0.3)
    p.tx('the reaction finished long ago', q(5, 'finished reacting'), 1130, 360, 50)
    p.tx('he put his nose to the real thing', q(5, 'He put his nose'), 1130, 540, 48)
    p.tx('Nothing.', q(5, 'Nothing. The smell'), 1120, 630, 150, R)

    p = Page(q(5, 'The smell cannot'))
    p.sk('helmet-a', q(5, 'It lasts for a few') - 0.3, 1060, 800, dy=20)
    p.tx('The smell cannot', q(5, 'The smell cannot') + 0.1, 160, 240, 92)
    p.tx('be brought home.', q(5, 'be brought home'), 160, 370, 92)
    p.tx('a few minutes after the dust meets air', q(5, 'It lasts for a few'), 160, 600, 50)
    p.tx('then gone for good', q(5, 'gone for good') - 0.5, 160, 700, 84, R)

    # ================= 6. WHAT IT DID TO THEM =================
    p = Page(q(6, 'That leaves'))
    p.tx('the last question', q(6, 'That leaves') + 0.2, 150, 90, 76, R)
    p.sk('boots', q(6, 'The crews did everything'), 60, 900, dy=70)
    p.tx('they brushed each other down', q(6, 'They brushed'), 1050, 290, 54)
    p.tx('later crews: a vacuum cleaner', q(6, 'Later missions'), 1050, 380, 54)
    p.tx('it made little difference', q(6, 'It made little'), 1050, 500, 62, R)
    p.tx('irritated eyes and noses,', q(6, 'Astronaut after astronaut'), 1050, 690, 54)
    p.tx('astronaut after astronaut', q(6, 'irritated eyes'), 1050, 770, 54)

    p = Page(q(6, "Schmitt's was the strongest"))
    p.sk('houston', q(6, 'he told Houston') - 0.6, 1120, 740, dy=-190)
    p.tx("Schmitt's: the strongest on record", q(6, "Schmitt's was the strongest") + 0.1, 130, 90, 52)
    p.tx('"It\'s come on pretty fast."', q(6, '"It\'s come on'), 120, 220, 74)
    p.tx('Houston:', q(6, 'The reply came back'), 130, 400, 52)
    p.tx('"Sounds like you\'ve got', q(6, '"Sounds like'), 120, 480, 70, R)
    p.tx('hay fever sensors."', q(6, 'hay fever sensors'), 130, 580, 70, R)
    # his reaction, walk by walk: three pencil bars getting shorter
    bx, by = 1050, 950
    p.line([(bx - 30, by), (bx + 560, by)], q(6, 'His hay fever faded') - 0.2, 0.4, Gp, 5)
    for i, (hh, key) in enumerate(((190, 'His hay fever faded'), (110, 'after his second'), (55, 'after the third'))):
        x = bx + 30 + i * 180; t = q(6, key)
        p.line([(x, by), (x, by - hh), (x + 90, by - hh), (x + 90, by)], t, 0.4, Gp, 6, seed=i)
        p.tx(f'walk {i + 1}', t + 0.2, x - 14, by + 4, 38, dur=0.3)
    p.tx('weaker each time', q(6, 'weaker again'), 150, 800, 62)

    p = Page(q(6, 'One man went'))
    p.sk('gear', q(6, 'A NASA flight surgeon') - 0.2, 70, 960, dy=-30)
    p.tx('one man went the other way', q(6, 'One man went') + 0.1, 1130, 110, 56, R)
    p.tx('a NASA flight surgeon', q(6, 'A NASA flight surgeon'), 1130, 230, 58)
    p.tx('handled the dusty gear', q(6, 'handled the dusty gear'), 1130, 310, 50)
    bx, by = 1180, 800
    p.line([(bx - 30, by), (bx + 560, by)], q(6, 'found that his reaction') - 0.2, 0.4, Gp, 5)
    for i, hh in enumerate((70, 150, 250)):
        x = bx + 30 + i * 180; t = q(6, 'found that his reaction') + 0.5 * i
        p.line([(x, by), (x, by - hh), (x + 90, by - hh), (x + 90, by)], t, 0.4, R, 6, seed=i)
    p.tx('worse every time', q(6, 'got worse every time') + 0.6, 1190, 830, 66, R)

    p = Page(q(6, 'The Apollo crews spent'))
    p.sk('dish', q(6, 'But in 2018') + 0.2, 60, 980, dy=40)
    p.tx('Apollo: three days at most. Symptoms passed.', q(6, 'The Apollo crews spent') + 0.1, 150, 70, 50)
    p.tx('2018', q(6, 'But in 2018'), 1150, 190, 130)
    p.tx('human lung cells', q(6, 'human lung cells'), 1150, 380, 58)
    p.tx('+ imitation Moon dust', q(6, 'with dust made to copy'), 1150, 460, 54)
    p.tx('up to 9 in 10 died', q(6, 'Up to nine'), 1140, 610, 84, R)
    p.tx('months of breathing it?', q(6, 'Nobody knows what months'), 1150, 790, 56)
    p.tx('Nobody knows.', q(6, 'Nobody knows what months') + 1.6, 1150, 870, 70)

    # ================= 7. THE TUBE =================
    p = Page(q(7, 'One more thing'))
    p.sk('coretube', q(7, 'Out in the valley') + 0.2, 60, 1000)
    p.tx('one more thing', q(7, 'One more thing') + 0.1, 1150, 120, 84, R)
    p.tx('same trip, 1972', q(7, 'on that trip'), 1160, 250, 56)
    p.tx('a metal tube, hammered in', q(7, 'hammered a metal tube'), 1160, 420, 52)
    p.tx('a core of the Moon', q(7, 'pulled up a core'), 1160, 510, 58)
    p.tx('sealed in the vacuum', q(7, 'sealed it right there'), 1160, 640, 66, R)

    p = Page(q(7, 'NASA put it away'))
    p.sk('tube', q(7, 'NASA put it away') + 0.3, 420, 1050, dy=-110)
    p.tx('put away unopened, on purpose', q(7, 'unopened, on purpose') - 0.3, 500, 60, 58)
    p.tx('for scientists not yet born', q(7, 'for scientists who'), 560, 140, 52)
    ly = 900
    p.line([(330, ly), (1590, ly)], q(7, 'It stayed sealed') - 0.3, 1.2, Gp, 6)
    p.line([(330, ly - 22), (330, ly + 22)], q(7, 'It stayed sealed') - 0.3, 0.2, Gp, 6, seed=1)
    p.line([(1590, ly - 22), (1590, ly + 22)], q(7, 'fifty years'), 0.2, Gp, 6, seed=2)
    p.tx('1972', q(7, 'It stayed sealed') - 0.2, 250, 930, 62, dur=0.3)
    p.tx('2022', q(7, 'fifty years') + 0.2, 1510, 930, 62, dur=0.3)
    p.tx('sealed for fifty years', q(7, 'fifty years') - 0.5, 690, 790, 70, R)

    p = Page(q(7, 'In 2022'))
    p.sk('pierce', q(7, 'In 2022') + 0.3, 60, 1020)
    p.tx('2022', q(7, 'In 2022'), 1170, 110, 130)
    p.tx('they finally pierced it', q(7, 'they finally pierced'), 1180, 300, 56)
    p.tx('"pop"', q(7, 'heard it pop') + 0.5, 1260, 430, 150, R, dur=0.3)
    p.tx('they drew off the gas inside', q(7, 'drew off the gas'), 1180, 650, 50)
    p.tx('sealed in since 1972', q(7, 'gas that had been sealed'), 1180, 735, 58, R)

    p = Page(q(7, 'As for the smell'))
    p.sk('lm', q(7, 'The next landing') - 0.3, 1120, 640, dy=-20)
    p.tx('As for the smell:', q(7, 'As for the smell') + 0.1, 160, 150, 70)
    p.tx('nobody has smelled it', q(7, 'nobody has smelled'), 160, 280, 84)
    p.tx('since Jack Schmitt took his helmet off', q(7, 'since Jack Schmitt'), 160, 420, 50)
    p.tx('next landing planned:', q(7, 'The next landing'), 160, 640, 58)
    p.tx('2028', q(7, 'planned for 2028') + 0.4, 160, 720, 170, R)

    p = Page(q(7, 'Somebody is going'))
    p.sk('helmet-a', q(7, 'lift off a helmet') - 0.5, 60, 1120)
    p.tx('climb back inside', q(7, 'climb back inside'), 1230, 170, 62)
    p.tx('seal the hatch', q(7, 'seal the hatch'), 1230, 270, 62)
    p.tx('lift off a helmet', q(7, 'lift off a helmet'), 1230, 370, 62)
    p.tx('We already know', q(7, 'We already know'), 1230, 590, 70)
    p.tx("the first thing they'll say.", q(7, 'the first thing'), 1230, 690, 58)
    p.tx('"Smells like..."', END - TAIL + 0.5, 1230, 830, 84, R)


def paper_tile():
    rng = np.random.default_rng(4); TW = W * 3
    def noise(div, amp):
        f = 360; n = (rng.normal(0, 1, (H // div, (TW + f) // div + 1)) * amp + 128).clip(0, 255).astype(np.uint8)
        a = np.array(Image.fromarray(n).resize((TW + f, H), Image.BICUBIC)).astype(np.float32) - 128
        w = np.linspace(0, 1, f, dtype=np.float32)[None, :]
        a[:, :f] = a[:, :f] * w + a[:, TW:TW + f] * (1 - w)          # the sheet wraps round with no seam
        return a[:, :TW]
    p = np.tile(K.PAPER, (H, TW, 1)) + noise(3, 20)[..., None] * 0.22 + noise(60, 60)[..., None] * 0.05 * np.array([1, 1, 1.5])
    return p


class Renderer:
    def __init__(self):
        build()
        self.P = paper_tile(); self.TW = self.P.shape[1]
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        self.vig = (1 - 0.10 * np.clip(np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)) - 0.6, 0, 1) ** 1.5)[..., None]
        self.cuts = []
        for p in PAGES[1:]:                           # leave a page only once its last mark has had a moment (up to 0.5 s late)
            last = max(e.t1 for e in PAGES[p.i - 1].E)
            c = max(p.t, min(last + 0.9, p.t + 0.5)); self.cuts.append((c - 0.55, c))
        self.spans = [(0, self.cuts[0][0])] + [(self.cuts[i][1], self.cuts[i + 1][0]) for i in range(len(self.cuts) - 1)] + [(self.cuts[-1][1], END)]

    def cam(self, t):
        x = 0.0
        for i, (a, b) in enumerate(self.cuts):
            if t >= a: x = (i + ease((t - a) / (b - a))) * W
        return x

    def frame(self, t):
        cx = int(self.cam(t)); i0 = cx // W
        idx = (np.arange(cx, cx + W) % self.TW)
        f = self.P[:, idx].copy()
        for pg in PAGES[i0:i0 + 2]:
            for e in pg.E:
                if e.x + e.w <= cx or e.x >= cx + W: continue
                a = e.alpha(t)
                if a is None: continue
                x0, x1 = max(e.x, cx), min(e.x + e.w, cx + W); y0, y1 = max(e.y, 0), min(e.y + e.h, H)
                if x1 <= x0 or y1 <= y0: continue
                aa = a[y0 - e.y:y1 - e.y, x0 - e.x:x1 - e.x, None]
                reg = f[y0:y1, x0 - cx:x1 - cx]
                f[y0:y1, x0 - cx:x1 - cx] = reg * (1 - aa) + e.col * aa
        im = Image.fromarray(np.clip(f * self.vig, 0, 255).astype(np.uint8))
        z = 1.0
        for a, b in self.spans:
            if a <= t < b: z = 1 + min(0.04, 0.004 * (b - a)) * (t - a) / (b - a)
        if z > 1.001:
            w2, h2 = W / z, H / z
            im = im.resize((W, H), Image.BICUBIC, box=((W - w2) / 2, (H - h2) / 2, (W + w2) / 2, (H + h2) / 2))
        return im


def sheet(times, out='/tmp/sheet.png', cols=4):
    R = Renderer()
    if not times: times = [min(b, END - 0.3) - 0.2 for a, b in R.spans]
    S = Image.new('RGB', (480 * cols, 270 * math.ceil(len(times) / cols)))
    for i, t in enumerate(times): S.paste(R.frame(t).resize((480, 270), Image.LANCZOS), ((i % cols) * 480, (i // cols) * 270))
    S.save(out); print(len(times), 'frames', 'END', round(END, 1), 'pages', len(PAGES))


def part(i, n, out):
    R = Renderer(); N = int(END * FPS); f0, f1 = N * i // n, N * (i + 1) // n
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '24',
                          '-preset', 'veryfast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for k in range(f0, f1):
        a = np.array(R.frame(k / FPS))
        if k < 12: a = (a * (k / 12)).astype(np.uint8)
        if k > N - 30: a = (a * ((N - k) / 30)).astype(np.uint8)
        p.stdin.write(a.tobytes())
    p.stdin.close(); p.wait()


def audio(out):
    ins = []; filt = []
    for k in range(7):
        ins += ['-i', HERE + f'audio/full/s{k + 1}.mp3']; filt.append(f'[{k}:a]adelay={int(OFF[k] * 1000)}|{int(OFF[k] * 1000)}[v{k}]')
    ins += ['-stream_loop', '1', '-i', HERE + 'audio/full/music.mp3']
    filt.append(f'[7:a]atrim=0:{END:.2f},volume=0.13,afade=t=in:d=2,afade=t=out:st={END - 4:.2f}:d=4[m]')
    filt.append(''.join(f'[v{k}]' for k in range(7)) + '[m]amix=inputs=8:normalize=0:duration=longest,alimiter=limit=0.95[a]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(filt), '-map', '[a]', '-t', f'{END:.2f}', '-c:a', 'aac', '-b:a', '192k', out], check=True)


def render(n=2):
    parts = [HERE + f'_part{i}.mp4' for i in range(n)]
    ps = [subprocess.Popen([sys.executable, __file__, 'part', str(i), str(n), parts[i]]) for i in range(n)]
    for p in ps: p.wait()
    open(HERE + '_list.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
    audio(HERE + '_a.m4a')
    out = HERE + 'Moon smell full v1.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', HERE + '_list.txt', '-i', HERE + '_a.m4a', '-c', 'copy', '-movflags', '+faststart', out], check=True)
    for p in parts + [HERE + '_list.txt', HERE + '_a.m4a']: os.remove(p)
    print('wrote', out, round(END, 1), 's')


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sheet': sheet([float(x) for x in sys.argv[2:]])
    elif cmd == 'part': part(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    elif cmd == 'render': render()
