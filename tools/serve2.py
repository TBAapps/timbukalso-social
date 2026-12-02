import http.server, os, sys, glob
root=sys.argv[1]
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=root,**k)
    def translate_path(s,path):
        p=super().translate_path(path.split('?')[0])
        if os.path.exists(p) and not os.path.isdir(p): return p
        if os.path.exists(p+'.html'): return p+'.html'
        d=os.path.dirname(p); g=glob.glob(os.path.join(glob.escape(d),'[[]*[]].html'))
        if g: return g[0]
        return p
    def log_message(s,*a): pass
http.server.ThreadingHTTPServer(('',int(sys.argv[2]) if len(sys.argv)>2 else 8765),H).serve_forever()
