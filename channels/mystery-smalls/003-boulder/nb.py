"""nb.py N: the next N drawings to send, short form (name | reference names | scene words after the standard wrapper)."""
import sys, prompts, os
sub = set(open('art/submitted.txt').read().split())
miss = [n for n in prompts.needed() if not prompts.have(n) and n not in sub][:int(sys.argv[1])]
open('art/submitted.txt', 'a').write(' ' + ' '.join(miss))
for n in miss:
    r = prompts.request(n)['input']; print(n, '|', ' '.join(u.split('/')[-1][:-4] for u in r['image_urls']), '|', r['prompt'][len(prompts.WRAP):])
