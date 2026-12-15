"""
Linear Algebra Bot - Web version (localhost)
--------------------------------------------
1. Keep this file in the SAME folder as linear_algebra_bot.py and la_solver.py
2. Run it in VS Code (Run button) or in the terminal:  python linear_algebra_web.py
3. Your browser opens at http://localhost:8000  (press Ctrl+C in the terminal to stop)

No installation needed. Uses only the Python standard library.
"""

import json
import os
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from Virus import TOPICS, find_answers
    from la_solver import solve
except ImportError:
    sys.exit("Please keep linear_algebra_web.py, linear_algebra_bot.py and la_solver.py in the same folder.")

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Meet Qamrosh, your friendly linear algebra study buddy.">
<title>Qamrosh — Your Algebra Study Buddy</title>
<style>
  :root{color-scheme:light;--bg:#fff9f5;--paper:#fffdfb;--sidebar:#4a263d;--rose:#f2c9c4;--rose-light:#fae9e5;
        --rose-pale:#fff1ed;--plum:#4a263d;--plum-soft:#704b61;--ink:#392936;--muted:#9a8390;--line:#efdedb;
        --gold:#c59b63;--code:#f8efeb;font-family:"Trebuchet MS","Segoe UI",sans-serif}
  @media(prefers-color-scheme:dark){
    :root{color-scheme:dark;--bg:#211821;--paper:#2b2029;--sidebar:#21171f;--rose:#6f4558;--rose-light:#3b2935;
          --rose-pale:#34242f;--plum:#f0c2cf;--plum-soft:#d7aeba;--ink:#f8eaf0;--muted:#c3a9b5;
          --line:#493541;--gold:#d0ad78;--code:#362832}
  }
  *{box-sizing:border-box}
  html,body{height:100%;margin:0}
  body{display:flex;background-color:var(--bg);background-image:radial-gradient(var(--rose) .65px,transparent .65px);background-size:18px 18px;color:var(--ink)}
  button,input{font:inherit}
  button:focus-visible,input:focus-visible{outline:2px solid var(--gold);outline-offset:3px}
  aside{display:flex;width:292px;flex:0 0 292px;flex-direction:column;padding:28px 20px 20px;background:var(--sidebar);color:#fff8f4;box-shadow:12px 0 35px rgba(74,38,61,.12);z-index:1}
  .brand{display:flex;align-items:center;gap:13px;padding:0 2px 28px}
  .logo{display:grid;width:50px;height:50px;flex:0 0 50px;place-items:center;border:1px solid rgba(255,248,244,.58);border-radius:50%;
        background:var(--rose);color:var(--plum);font-family:Georgia,serif;font-size:25px;box-shadow:0 0 0 5px rgba(255,248,244,.08)}
  .brand h1{margin:0;color:#fff8f4;font-family:Georgia,serif;font-size:22px;font-weight:500;letter-spacing:.2px}
  .brand small{display:block;margin-top:5px;color:#e2cbd5;font-size:11px;letter-spacing:.08em;text-transform:uppercase}
  .sidebar-heading{margin:0 0 9px 3px;color:#d8b8c7;font-size:10px;font-weight:700;letter-spacing:.18em;text-transform:uppercase}
  .search{width:100%;margin-bottom:13px;padding:11px 13px;border:1px solid rgba(255,248,244,.22);border-radius:4px;
          background:rgba(255,248,244,.09);color:#fff8f4;outline:none}
  .search::placeholder{color:#d4b8c5}
  .search:focus{border-color:var(--rose);background:rgba(255,248,244,.14)}
  .topics{display:grid;flex:1;align-content:start;gap:3px;min-height:0;overflow:auto}
  .topic{padding:10px 12px;border:0;border-radius:3px;background:transparent;color:#f8e9ef;cursor:pointer;text-align:left;transition:background .18s ease,padding .18s ease}
  .topic:hover,.topic:focus-visible{padding-left:16px;background:rgba(255,248,244,.11);color:#fff}
  .sidebar-note{margin-top:20px;padding:15px 14px;border:1px solid rgba(255,248,244,.22);color:#ead4dc;font-family:Georgia,serif;font-size:14px;font-style:italic;line-height:1.5}
  main{display:flex;min-width:0;flex:1;flex-direction:column}
  header{display:flex;min-height:78px;align-items:center;justify-content:space-between;gap:16px;padding:16px clamp(20px,5vw,72px);border-bottom:1px solid var(--line);background:var(--paper)}
  header h2{margin:0;color:var(--plum);font-family:Georgia,serif;font-size:20px;font-weight:500}
  header span{color:var(--muted);font-size:11px;letter-spacing:.06em;text-align:right}
  #chat{display:flex;width:100%;max-width:1000px;flex:1;flex-direction:column;gap:22px;overflow-y:auto;align-self:center;padding:36px clamp(20px,5vw,72px);scroll-behavior:smooth}
  .msg{width:fit-content;max-width:min(760px,100%);padding:17px 20px;border:1px solid var(--line);border-radius:3px 18px 18px 18px;
       background:var(--paper);line-height:1.7;font-size:15px;overflow-wrap:anywhere;box-shadow:0 7px 20px rgba(74,38,61,.045);animation:pop .25s ease}
  @keyframes pop{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
  .user{align-self:flex-end;border-color:var(--plum);border-radius:18px 3px 18px 18px;background:var(--plum);color:#fff8f4}
  .bot{align-self:flex-start}
  .bot h3{margin:0 0 9px;color:var(--plum);font-family:Georgia,serif;font-size:23px;font-weight:500}
  .welcome-kicker{margin-bottom:8px;color:var(--gold);font-size:10px;font-weight:700;letter-spacing:.2em}
  .bot.welcome{width:min(760px,100%);padding:clamp(22px,4vw,38px);border-color:var(--rose);background:var(--rose-pale)}
  .bot.welcome h3{font-size:clamp(27px,4vw,36px)}
  .bot.welcome .l{max-width:590px}
  .bot .l{margin:2px 0}
  .bot .b{padding-left:18px;position:relative}
  .bot .b::before{content:"•";position:absolute;left:4px;color:var(--gold)}
  .bot .m,.sol{padding:10px 12px;border:1px solid var(--line);border-left:3px solid var(--rose);border-radius:3px;background:var(--code);
              font-family:Consolas,"Courier New",monospace;white-space:pre-wrap;overflow-wrap:anywhere}
  .bot .m{margin:4px 0;font-size:14px;overflow-x:auto}
  .sol{margin:0;padding:16px;font-size:13.5px;line-height:1.6;overflow-x:auto;white-space:pre}
  .chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:15px}
  .chip{padding:8px 13px;border:1px solid var(--rose);border-radius:3px 14px 14px 14px;background:var(--paper);color:var(--plum);cursor:pointer;transition:transform .18s ease,background .18s ease}
  .chip:hover,.chip:focus-visible{transform:translateY(-2px);background:var(--rose-light)}
  .label{margin:14px 0 6px;color:var(--muted);font-size:10px;font-weight:700;letter-spacing:.15em;text-transform:uppercase}
  .typing span{display:inline-block;width:7px;height:7px;margin-right:4px;border-radius:50%;background:var(--gold);animation:b 1s infinite}
  .typing span:nth-child(2){animation-delay:.15s}.typing span:nth-child(3){animation-delay:.3s}
  @keyframes b{0%,60%,100%{transform:translateY(0)}30%{transform:translateY(-5px)}}
  form{display:flex;gap:12px;padding:16px clamp(20px,5vw,72px) 24px;border-top:1px solid var(--line);background:var(--paper)}
  form input{min-width:0;flex:1;padding:15px 17px;border:1px solid var(--line);border-radius:3px;background:var(--bg);color:var(--ink);font-size:15px;outline:none}
  form input::placeholder{color:var(--muted)}
  form input:focus{border-color:var(--rose);box-shadow:0 0 0 3px var(--rose-light)}
  form button{padding:0 23px;border:0;border-radius:3px;background:var(--plum);color:#fff8f4;cursor:pointer;font-family:Georgia,serif;font-size:16px;transition:background .18s ease,transform .18s ease}
  form button:hover{transform:translateY(-1px);background:var(--plum-soft)}
  @media(max-width:720px){aside{display:none}header{min-height:65px;padding:13px 16px}header h2{font-size:17px}#chat{gap:16px;padding:22px 16px}form{padding:12px 16px 16px}form button{padding:0 17px}}
</style>
</head>
<body>
<aside>
  <div class="brand"><div class="logo" aria-hidden="true">Q</div><div><h1>Qamrosh</h1><small>Your algebra study buddy</small></div></div>
  <label class="sidebar-heading" for="search">A little study menu</label>
  <input id="search" class="search" placeholder="Find a topic...">
  <div id="topics" class="topics"></div>
  <div class="sidebar-note">"One little step at a time, lovely."</div>
</aside>
<main>
  <header><h2>Our little study corner</h2><span id="count"></span></header>
  <div id="chat"></div>
  <form id="form">
    <input id="q" autocomplete="off" placeholder="Ask me anything, or try a matrix..." autofocus>
    <button type="submit">Ask Qamrosh</button>
  </form>
</main>

<script>
const chat = document.getElementById('chat');
const topicsBox = document.getElementById('topics');
let TOPICS = [];

function esc(s){ return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;'); }

function formatAnswer(text){
  return text.split('\n').map(line=>{
    if(!line.trim()) return '<div class="gap"></div>';
    const t = esc(line.trim());
    if(/^- /.test(t)) return '<div class="l b">'+t.slice(2)+'</div>';
    if(/^\d+\.\s/.test(t)) return '<div class="l b">'+t+'</div>';
    if(/^[A-Za-z][^:=]{2,60}:$/.test(t)) return '<div class="l k">'+t+'</div>';
    if(/^\s{2,}/.test(line) || /[=^]/.test(t) && t.length < 70) return '<div class="m">'+t+'</div>';
    return '<div class="l">'+t+'</div>';
  }).join('');
}

function addUser(text){
  const d = document.createElement('div'); d.className='msg user'; d.textContent=text; chat.appendChild(d); scroll();
}
function addTyping(){
  const d = document.createElement('div'); d.className='msg bot typing'; d.innerHTML='<span></span><span></span><span></span>';
  chat.appendChild(d); scroll(); return d;
}
function addBot(data){
  const d = document.createElement('div'); d.className='msg bot';
  if(!data.name){
    d.innerHTML = '<div class="l">'+esc(data.answer)+'</div>';
  } else {
    d.innerHTML = '<h3>'+esc(data.name)+'</h3>'+(data.solver ? '<pre class="sol">'+esc(data.answer)+'</pre>' : formatAnswer(data.answer));
    if(data.related && data.related.length){
      d.innerHTML += '<div class="label">Related topics</div><div class="chips">'+
        data.related.map(r=>'<button class="chip" data-i="'+r.index+'">'+esc(r.name)+'</button>').join('')+'</div>';
    }
  }
  chat.appendChild(d); scroll();
  d.querySelectorAll('.chip').forEach(c=>c.onclick=()=>askTopic(+c.dataset.i));
}
function scroll(){ chat.scrollTop = chat.scrollHeight; }

async function send(payload, shown){
  addUser(shown);
  const t = addTyping();
  try{
    const r = await fetch('/api/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
    const data = await r.json();
    await new Promise(ok=>setTimeout(ok,350));
    t.remove(); addBot(data);
  }catch(e){
    t.remove(); addBot({answer:'Could not reach the server. Is the Python script still running?'});
  }
}
function askText(q){ send({q:q}, q); }
function askTopic(i){ send({index:i}, TOPICS[i].name); }

function renderTopics(filter=''){
  topicsBox.innerHTML='';
  TOPICS.forEach((t,i)=>{
    if(filter && !t.name.toLowerCase().includes(filter.toLowerCase())) return;
    const b=document.createElement('button'); b.className='topic'; b.textContent=t.name; b.onclick=()=>askTopic(i);
    topicsBox.appendChild(b);
  });
}

document.getElementById('form').onsubmit = e=>{
  e.preventDefault();
  const q = document.getElementById('q'); const v = q.value.trim();
  if(v){ askText(v); q.value=''; }
};
document.getElementById('search').oninput = e=>renderTopics(e.target.value);

(async function init(){
  const r = await fetch('/api/topics'); TOPICS = await r.json();
  renderTopics();
  document.getElementById('count').textContent = TOPICS.length + ' topics';
  const d = document.createElement('div'); d.className='msg bot welcome';
  d.innerHTML = '<div class="welcome-kicker">YOUR FRIENDLY ALGEBRA GUIDE</div><h3>Hi, I\'m Qamrosh!</h3><div class="l">Think of me as your study buddy for all things linear algebra. I can make tricky ideas feel simple and walk you through problems one sweet little step at a time. Where shall we start?</div>'+
    '<div class="chips">'+['What is an eigenvalue?','Rank nullity theorem','Explain SVD','determinant of [[1,2],[3,4]]','solve 2x + y = 5, x + 3y = 10','eigenvalues of [[4,1],[2,3]]','inverse of [[2,1],[1,1]]','rank of [[1,2,3],[2,4,6]]','gram schmidt (1,1,0) (1,0,1) (0,1,1)']
    .map(s=>'<button class="chip">'+s+'</button>').join('')+'</div>';
  chat.appendChild(d);
  d.querySelectorAll('.chip').forEach(c=>c.onclick=()=>askText(c.textContent));
})();
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._send(200, HTML, "text/html; charset=utf-8")
        elif self.path == "/api/topics":
            self._send(200, json.dumps([{"name": t["name"]} for t in TOPICS]))
        else:
            self._send(404, json.dumps({"error": "not found"}))

    def do_POST(self):
        if self.path != "/api/ask":
            return self._send(404, json.dumps({"error": "not found"}))
        try:
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length) or b"{}")
        except (ValueError, json.JSONDecodeError):
            return self._send(400, json.dumps({"answer": "Bad request."}))

        # Clicked a topic directly
        if isinstance(body.get("index"), int) and 0 <= body["index"] < len(TOPICS):
            t = TOPICS[body["index"]]
            return self._send(200, json.dumps({"name": t["name"], "answer": t["answer"], "related": []}))

        query = str(body.get("q", "")).strip()
        sol = solve(query)  # numericals first
        if sol:
            return self._send(200, json.dumps({"name": "Step-by-step solution", "answer": sol,
                                               "related": [], "solver": True}))
        results = find_answers(query)
        if not results:
            msg = ("Sorry, I could not find that in my notes. Try different words "
                   "(for example: 'eigenvalue', 'rank', 'basis', 'determinant') or pick a topic from the list.")
            return self._send(200, json.dumps({"answer": msg}))

        best = results[0][1]
        related = [{"name": t["name"], "index": TOPICS.index(t)} for _, t in results[1:]]
        self._send(200, json.dumps({"name": best["name"], "answer": best["answer"], "related": related}))

    def log_message(self, *args):
        pass  # keep the terminal clean


def main():
    server = None
    for port in range(8000, 8011):
        try:
            server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
            break
        except OSError:
            continue
    if server is None:
        sys.exit("Could not start the server: ports 8000-8010 are all busy.")

    url = f"http://localhost:{server.server_address[1]}"
    print(f"Linear Algebra Bot is running at {url}")
    print("Press Ctrl+C to stop.")
    threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped. Bye!")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()