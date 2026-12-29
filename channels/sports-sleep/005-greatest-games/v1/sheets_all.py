"""Contact sheets for every picture in video 1, in video order, darkened the way the video shows them (look.py)."""
import subprocess
O = '/home/claude/sports-sleep/sheets005/005 Video 1 '
G = {
 'intro and close': [('a00', 'Intro: the fireplace lounge'), ('e01', 'Close: the fire burned low'), ('e02', 'Close: Lambeau Field today, at night')],
 'game 1 drawings': [('t01a', '1  Outside Yankee Stadium, 1958'), ('yank_dark', '2  Yankee Stadium'), ('t01f', '3  A Pittsburgh sandlot'),
   ('t01i', '4  The Colts locker room'), ('t01n', '5  A family watching on TV'), ('t01r', '6  The late drive'), ('t01z', '7  Ameche scores'),
   ('t01ze', '8  Baltimore row houses that night')],
 'game 2 drawings': [('t02a', '1  Outside Candlestick before the game'), ('cand_dark', '2  Candlestick Park'), ('t02c', '3  Bill Walsh teaching his offense'),
   ('t02d', '4  Joe Montana drops back (darker)'), ('t02e', '5  Dwight Clark at Clemson'), ('t02m', '6  The Catch (darker)'), ('t02n', '7  The stadium erupts'),
   ('t02s', '8  Outside Candlestick after the game')],
 'game 3 drawings': [('t03a', '1  Green Bay at dawn'), ('t03d', '2  A kitchen thermometer before sunrise'), ('lamb_dark', '3  Lambeau Field'),
   ('t03i', '4  Starr drops back on the ice'), ('t03q', '5  The quarterback sneak'), ('t03r', '6  Lambeau erupts at dusk'),
   ('t03s', '7  The Packers locker room'), ('t03t', '8  The team plane on the frozen runway')],
 'game 4 drawings': [('t04a', '1  The Orange Bowl at dusk'), ('oran_dark', '2  Inside the Orange Bowl'), ('t04c', '3  Kellen Winslow catches one'),
   ('t04m', '4  Exhausted in overtime'), ('t04o', '5  The winning field goal'), ('t04q', '6  The empty stadium after'),
   ('t04r', '7  The flight home')],
 'game 5 drawings': [('t05a', '1  Rich Stadium before the game'), ('rich_dark', '2  Rich Stadium'), ('t05g', '3  Halftime, down 28 to 3'),
   ('t05i', '4  Fans heading for the exits'), ('t05n', '5  Andre Reed scores'), ('t05r', '6  Frank Reich at the podium'),
   ('t05s', '7  Snow on the empty stadium')],
 'game 6 drawings': [('t06a', '1  Tailgating outside Arrowhead'), ('arro_dark', '2  Arrowhead Stadium'), ('t06h', '3  Gabriel Davis in the corner'),
   ('t06l', '4  Tyreek Hill breaks loose'), ('t06q', '5  The tying field goal'), ('t06s', '6  Kelce wins it in overtime'),
   ('t06v', '7  Arrowhead late that night')],
 'game 7 drawings': [('t07a', '1  Kansas City on Christmas afternoon'), ('muni_dark', '2  Municipal Stadium'), ('t07g', '3  The halftime band'),
   ('t07h', '4  Christmas dinner waiting'), ('t07k', '5  The missed field goal'), ('t07p', '6  Yepremian wins it in double overtime'),
   ('t07q', '7  The Chiefs locker room'), ('t07s', '8  Christmas night, dinner at last')],
}
for name, items in G.items():
    subprocess.run(['python3', 'sheet.py', O + name + '.jpg'] + [f'{k}:{l}' for k, l in items], check=True)
