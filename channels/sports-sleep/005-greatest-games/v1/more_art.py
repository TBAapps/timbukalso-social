"""Dec 28 night: more pictures per game, new viewpoints (Nick: 'do the same for all other games').
R = new viewpoint drawn with that game's stadium master as reference; D = plain new drawing from the script cue.
Writes /tmp/more_b{n}.json (submit_jobs requests) and /tmp/more_b{n}_keys.json."""
import json, re, sys
src = open('arts.py').read()
DARK = eval('(' + re.search(r"DARK = \((.*?)\)\n", src, re.S).group(1) + ')')
db = json.load(open('arts_jobs.json'))
S = open('../script-video-1.md').read(); C = {k: ' '.join(d.split()) for k, d in re.findall(r'\[art (\w+): (.*?)\]', S, re.S)}
STAD = {
 'yank_dark': 'this old ballpark: its huge triple-decked grandstand wrapping around, the football field laid across the baseball infield and outfield, the bleachers',
 'cand_dark': 'this stadium: an enclosed two-deck concrete bowl beside the bay, light towers above the rim',
 'oran_dark': 'this stadium: a horseshoe-shaped bowl open at one end, with the city skyline and palm trees beyond the open end',
 'rich_dark': 'this stadium: one big single-level bowl dug into the ground, flat snowy farmland around it',
 'arro_dark': 'this stadium: three tiers of red seats with a wavy upper rim, rolling plains beyond',
 'muni_dark': 'this old ballpark: a roofed grandstand along one side, open bleachers, tall steel light towers, the football field laid across the baseball field',
}
def REF(m): return ('Use this picture only as the reference for how ' + STAD[m].split(':')[0] + ' looks (' + STAD[m].split(': ',1)[1] + '), and for the dark coloured-pencil style. Draw a completely new '
                    'picture from the new viewpoint the scene below describes; do not copy this picture\'s framing. ')
SCALE = (' Everyone is drawn at true life size against the field: a standing player is only about as tall as two yards of field, so the gap '
         'between two neighbouring yard lines is more than twice as wide as a player is tall. Every player is where he naturally would be, '
         'each team on its own side of the ball.')
TAIL = ' No numbers on jerseys or field, no logos, no readable text; nobody\'s face shown up close (people seen from behind or far away).'
U = {
 1: ' Colts: white jerseys with blue trim, white pants, plain white helmets with single-bar facemasks. Giants: dark blue jerseys, gray pants, plain dark blue helmets. 1958: black high-top shoes; the goal posts stand on the goal line.',
 2: ' 49ers: red jerseys with white trim, gold pants, plain gold helmets. Cowboys: white jerseys with blue trim, silver-blue pants, plain silver helmets.',
 4: ' Chargers: white jerseys with blue and gold trim, white pants, plain dark blue helmets. Dolphins: aqua jerseys with orange trim, white pants, plain white helmets.',
 5: ' Bills: royal blue jerseys with red and white trim, white pants, plain white helmets. Oilers: white jerseys with light blue and red trim, light blue pants, plain light blue helmets.',
 6: ' Chiefs: red jerseys with white trim, white pants, plain red helmets, no gold anywhere. Bills: white jerseys with royal blue and red trim, white pants, plain white helmets.',
 7: ' Chiefs: red jerseys with white trim, white pants, plain red helmets. Dolphins: white jerseys with aqua and orange trim, white pants, plain white helmets. 1971: the goal posts stand on the goal line.',
}
KICK = ' The view is from directly behind the kicker and the holder, so the ball flies away from us toward the goal post ahead.'
P = [  # (key, game, mode, master, scene, scale?)
 ('t01c', 1, 'D', None, C['t01c'], 0),
 ('t01d', 1, 'R', 'yank_dark', 'on the Giants sideline of this same old ballpark late on the winter afternoon, seen from behind: two assistant coaches standing side by side, one shorter and stocky in a camel overcoat, the other tall and lean in a dark overcoat and a narrow-brimmed hat, both watching the field, Giants players along the bench beside them, the field and the packed grandstand beyond.', 0),
 ('t01g', 1, 'D', None, C['t01g'], 0),
 ('t01h', 1, 'D', None, C['t01h'], 0),
 ('t01m', 1, 'R', 'yank_dark', 'the crowd of this same old ballpark on its feet roaring, seen from field level looking up into the packed lower deck and the decks above it: rows and rows of men in dark overcoats and hats with their arms raised, a few holding up newspapers, the long shadow of the upper deck falling across them in the late winter light.', 0),
 ('t01x', 1, 'R', 'yank_dark', 'the sideline of this same old ballpark at dusk: a tangle of thick black television cables running along the ground beside a big boxy 1950s television camera on a tripod, a technician in a heavy coat kneeling with his back to us to look at a cable plug, players and the field beyond.', 0),
 ('t01za', 1, 'R', 'yank_dark', 'after the game at dusk, seen from field level in this same old ballpark: Colts players walking off the field together toward the dugout, some with helmets in hand, seen from behind, fans in overcoats and hats spilling out onto the field around them cheering, lights coming on in the grandstand.', 0),
 ('t02b', 2, 'R', 'cand_dark', 'on the 49ers sideline on a gray afternoon, seen from behind and a little to the side so his face is hidden: a silver-haired coach in a sweater and a headset holding a play sheet, 49ers players along the sideline, the field and the packed two-deck stands of this same stadium beyond.', 0),
 ('t02g', 2, 'R', 'cand_dark', 'on the Cowboys sideline, seen from behind: a huge, very tall Cowboys defensive end with his helmet off in his hand, towering over the teammates around him, the field, the gray sky and the packed stands of this same stadium beyond.', 0),
 ('t02i', 2, 'R', 'cand_dark', 'seen from field level looking up into the lower stands of this same stadium: 49ers fans in red and gold jackets standing and leaning forward nervously, some with their hands over their mouths, in the gray late-afternoon light, every face small.', 0),
 ('t02k', 2, 'R', 'cand_dark', 'a timeout late in the game, seen from behind: the silver-haired coach in a sweater and headset kneeling on the sideline beside his quarterback, who wears a red jersey and gold pants, the coach pointing at a play sheet, the field and the stands of this same stadium beyond.', 0),
 ('t02l', 2, 'R', 'cand_dark', 'the last drive, seen at field level from behind the play: the 49ers quarterback rolling out to his right toward the sideline with the ball held up to throw, three big Cowboys defenders chasing him with their arms raised; out ahead, a tall 49ers receiver running along the back of the end zone, the goal post at the back of the end zone, the packed stands beyond.', 1),
 ('t02o', 2, 'R', 'cand_dark', 'the Cowboys\' last drive, seen at field level from behind the play: a 49ers defensive back reaching out with one hand and grabbing a Cowboys receiver by the back of his collar as he runs up the middle of the field, other players chasing, the far end zone ahead, the crowd on its feet.', 1),
 ('t02q', 2, 'D', None, C['t02q'], 0),
 ('t04c', 4, 'R', 'oran_dark', 'on a humid night, seen at field level from behind the play: a very big, fast Chargers tight end catching a pass in stride over the middle of the field, Dolphins defenders chasing him, the Chargers quarterback far behind, the white yard lines running across the field toward the far goal post at the back of the far end zone, the packed stands beyond.', 1),
 ('t04m', 4, 'R', 'oran_dark', 'deep in overtime on a hot, humid night, seen from the sideline at field level: players from both teams staggering slowly back toward their huddles, some bent over with their hands on their knees, one lying flat on the grass with a trainer kneeling beside him, sweat shining under the lights.', 1),
 ('t04f', 4, 'R', 'oran_dark', 'a punt return on a humid night, seen from behind the Chargers returner racing up the sideline with the ball, Dolphins players diving after him and missing, the white sideline under his feet, the far end zone and its goal post ahead.', 1),
 ('t04g', 4, 'R', 'oran_dark', 'on the Dolphins sideline at night, seen from behind: a coach in a short-sleeved white shirt putting his hand on the shoulder of a tall backup quarterback in an aqua jersey who is pulling on his white helmet, players along the bench, the bright field beyond.', 0),
 ('t04h', 4, 'R', 'oran_dark', 'a trick play at night, seen from behind the Dolphins offense: a Dolphins receiver who has just caught a short pass over the middle turning and pitching the ball backward to a Dolphins running back sweeping past him at full speed, Chargers defenders closing in a step too late, the end zone ahead.', 1),
 ('t04i', 4, 'R', 'oran_dark', 'seen from field level looking up into the stands of this same stadium at night: Dolphins fans in aqua and orange shirts on their feet roaring with their arms raised, sweat shining under the lights, palm trees dark against the night sky beyond the open end, every face small.', 0),
 ('t04j', 4, 'R', 'oran_dark', 'on the Chargers bench on a humid night, seen from behind: a big tight end in a white jersey sitting slumped on the bench, a trainer holding a cup of water for him and another kneeling to work on his leg, the bright field beyond.', 0),
 ('t04l', 4, 'R', 'oran_dark', 'the last play of regulation, a Dolphins field goal try at night: the Dolphins kicking team lined up, and a very tall Chargers player leaping high in the middle of the line with his arms up, his hand blocking the ball just after it leaves the kicker\'s foot, the goal post at the back of the end zone ahead.' + KICK, 1),
 ('t04p', 4, 'R', 'oran_dark', 'after the game at night, seen from behind: a big Chargers tight end in a white jersey being helped off the field by two teammates, one arm over each of their shoulders, his helmet off and his head down, walking slowly toward the tunnel, the stands emptying.', 0),
 ('t05d', 5, 'R', 'oran_dark', 'the same stadium on a warm November evening in 1984, a college game, seen from high in the stands: a young quarterback in a red college jersey with white trim and a white helmet throwing a pass on the lit field, players in orange and green jerseys chasing him, palm trees beyond the open end.', 1),
 ('t05f', 5, 'R', 'rich_dark', 'the first half, seen at field level from behind the Oilers offense: the Oilers quarterback throwing a smooth, easy pass, his line blocking the Bills rushers, an Oilers receiver wide open far downfield, the gray winter sky over this same stadium.', 1),
 ('t05h', 5, 'R', 'rich_dark', 'the second half, seen at field level from behind the Bills offense: the Bills quarterback throwing a pass, his line holding off the Oilers rushers, a Bills receiver breaking open downfield, the half-empty stands of this same stadium beyond.', 1),
 ('t05j', 5, 'R', 'rich_dark', 'an onside kick, seen from behind the Bills kicking team running down the field: the ball bouncing along the grass just ahead of them, the Bills kicker diving for it himself, Oilers players turning back too late, the gray winter afternoon.', 1),
 ('t05l', 5, 'R', 'rich_dark', 'outside this same stadium on a gray winter afternoon, seen from a little distance in the parking lot: fans in blue and red winter coats climbing back over a chain-link fence toward the stadium, a few cars parked crooked with their doors open, the low rim of the bowl and its lights just beyond.', 0),
 ('t05m', 5, 'R', 'rich_dark', 'the stands of this same stadium, seen from field level: fans in blue and red winter coats climbing back into the seats, some still in the aisles, everyone on their feet cheering and waving, the gaps of empty seats filling back in, every face small.', 0),
 ('t05p', 5, 'R', 'rich_dark', 'the winning field goal in overtime: the Bills kicking team lined up, the ball rising end over end straight between the uprights of the goal post at the back of the end zone, Oilers players leaping too late, the crowd on its feet.' + KICK, 1),
 ('t06l', 6, 'R', 'arro_dark', 'a long touchdown run at night, seen at field level from behind the play: a small, very fast Chiefs receiver sprinting away with the ball up the middle of the field, Bills defenders chasing far behind him, the far end zone and goal post ahead, the red stands roaring.', 1),
 ('t06b', 6, 'R', 'arro_dark', 'at night, seen at field level from behind the Chiefs offense: the Chiefs quarterback throwing a pass sidearm while running to his left, Bills pass rushers closing on him, a Chiefs receiver open downfield, the red stands of this same stadium beyond.', 1),
 ('t06c', 6, 'R', 'arro_dark', 'on the Chiefs sideline at night, seen from behind: an older, heavyset coach in a red jacket and headset holding a big laminated play sheet, Chiefs players along the sideline, the bright field and the red stands beyond.', 0),
 ('t06d', 6, 'R', 'arro_dark', 'at night, seen at field level from behind the Bills offense: a big, strong Bills quarterback dropping back to throw a long pass, his line holding off the Chiefs rushers, a Bills receiver racing deep, the red stands beyond.', 1),
 ('t06f', 6, 'D', None, 'a big outdoor football stadium outside Buffalo on a snowy winter morning, seen from across its snowy parking lot: rows of pickup trucks and campers with grills smoking, fans in blue and red winter coats and stocking caps throwing footballs and laughing, the stadium rising beyond, every face small', 0),
 ('t06n', 6, 'R', 'arro_dark', 'the Bills sideline after a late touchdown, seen from behind: Bills players hugging and jumping, a few still watching the field, the stands across the field full of Chiefs fans in red.', 0),
 ('t06r', 6, 'R', 'arro_dark', 'the overtime coin toss at midfield at night, seen from a little distance behind: two team captains, one Chiefs and one Bills, standing with a referee in a black-and-white striped shirt, a coin spinning high in the air above them, the empty field around them and the red stands beyond.', 0),
 ('t06t', 6, 'R', 'arro_dark', 'after the game at night, seen from behind: the Bills quarterback in a white jersey walking slowly off the field with his helmet in his hand, Chiefs players celebrating far away in the end zone, the red stands roaring.', 0),
 ('t07k', 7, 'R', 'muni_dark', 'a missed field goal late in the game on a gray afternoon: the Chiefs kicking team lined up, the ball sailing just wide of the right upright of the goal post standing on the goal line ahead, Dolphins players leaping in celebration, the crowd frozen.' + KICK, 1),
 ('t07p', 7, 'R', 'muni_dark', 'the winning field goal in the second overtime at dusk: the Dolphins kicking team lined up, the ball rising end over end straight between the uprights of the goal post standing on the goal line ahead, Chiefs players with their hands on their helmets, the light towers glowing.' + KICK, 1),
 ('t07c', 7, 'R', 'muni_dark', 'on the Chiefs sideline on a gray afternoon, seen from behind and to the side so his face is hidden: a short, cheerful coach in a sharp blazer and slacks holding a rolled-up program, Chiefs players along the bench, the field and the crowded stands of this same ballpark beyond.', 0),
 ('t07e', 7, 'D', None, C['t07e'], 0),
 ('t07i', 7, 'R', 'muni_dark', 'a kickoff return late in the game, seen from behind the Chiefs returner racing up the field with the ball, Dolphins tacklers diving at him and missing, the far end zone ahead, the gray afternoon.', 1),
 ('t07l', 7, 'R', 'muni_dark', 'between periods in the late-afternoon gray light, seen from field level: tired players from both teams standing around on the field, some with helmets off, trainers handing out cups of water, the crowded stands of this same ballpark beyond.', 1),
 ('t07n', 7, 'R', 'muni_dark', 'on the Dolphins sideline late in the afternoon, seen from behind: an exhausted Dolphins player in a white jersey sitting alone at the end of a wooden bench, a towel over his head, his helmet beside him, steam rising faintly from his shoulders, the field beyond.', 0),
 ('t07o', 7, 'R', 'muni_dark', 'the second overtime at dusk, seen at field level from behind the Dolphins offense: a big Dolphins fullback running hard through a gap in the middle of the line, Chiefs defenders diving at him, the light towers of this same ballpark glowing.', 1),
 ('t07r', 7, 'D', None, C['t07r'], 0),
]
if __name__ == "__main__":
    R = []
    for k, g, mode, m, s, sc in P:
        if mode == 'D':
            R.append((k, {'endpoint_id': 'google/nano-banana-2.1', 'input': {'prompt': DARK + s + '.' + TAIL, 'aspect_ratio': '16:9', 'resolution': '2K'}}))
        else:
            R.append((k, {'endpoint_id': 'google/nano-banana-2.1/edit', 'input': {'prompt': REF(m) + DARK + s + (SCALE if sc else '') + U[g] + TAIL, 'image_urls': [db[m]['url']], 'aspect_ratio': '16:9', 'resolution': '2K'}}))
    for b in range(0, len(R), 16):
        part = R[b:b + 16]; reqs = []
        for i, (k, r) in enumerate(part): r['index'] = i; reqs.append(r)
        json.dump(reqs, open(f'/tmp/more_b{b // 16}.json', 'w')); json.dump({'keys': [k for k, _ in part], 'ref': 'more'}, open(f'/tmp/more_b{b // 16}_keys.json', 'w'))
        print(b // 16, len(part), [k for k, _ in part])
