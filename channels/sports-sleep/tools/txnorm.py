"""Compare whisper transcripts with the script, word by word; print every disagreement with context."""
import json,re,difflib,sys
P=json.load(open('/home/claude/timbukalso-social/channels/sports-sleep/001-super-bowl/voice_pieces.json'))
ONES='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS='_ _ twenty thirty forty fifty sixty seventy eighty ninety'.split()
def num2w(n):
    n=int(n)
    if n<20: return ONES[n]
    if n<100: return TENS[n//10]+('' if n%10==0 else ' '+ONES[n%10])
    if n<1000: return ONES[n//100]+' hundred'+('' if n%100==0 else ' '+num2w(n%100))
    if 1100<=n<2000 and n%100: return num2w(n//100)+' '+num2w(n%100)
    if n<2000 and n%100==0 and n!=1000: return num2w(n//100)+' hundred'
    return num2w(n//1000)+' thousand'+('' if n%1000==0 else ' '+num2w(n%1000))
def norm(s):
    s=s.lower().replace('49ers','forty niners').replace('-',' ')
    s=re.sub(r'(\d+)(st|nd|rd|th)\b',lambda m:m.group(1),s)
    s=re.sub(r'\d+',lambda m:num2w(m.group()),s)
    s=re.sub(r"[^a-z' ]",' ',s).replace("'",'')
    return s.split()
