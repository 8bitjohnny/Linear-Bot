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
<title>Linear Algebra Bot</title>
<style>
  :root{
    --bg:#f4f6fb; --panel:#ffffff; --text:#1c2333; --muted:#6b7385; --line:#e3e7f0;
    --accent:#4f46e5; --accent2:#7c3aed; --bot:#eef0fb; --user:#4f46e5; --code:#f1f3f9;
  }
  @media (prefers-color-scheme: dark){
    :root{ --bg:#0f1220; --panel:#171b2e; --text:#e8ebf6; --muted:#9097ad; --line:#262b45;
           --accent:#8b8cff; --accent2:#a78bfa; --bot:#1f2440; --user:#5b5bd6; --code:#10142a; }
  }
  *{box-sizing:border-box}
  html,body{height:100%;margin:0}
  body{font-family:"Segoe UI",system-ui,-apple-system,Roboto,sans-serif;background:var(--bg);color:var(--text);display:flex}
  /* Sidebar */
  aside{width:290px;background:var(--panel);border-right:1px solid var(--line);display:flex;flex-direction:column}
  .brand{padding:20px 18px 14px;display:flex;align-items:center;gap:12px}
  .logo{width:42px;height:42px;border-radius:12px;background:linear-gradient(135deg,var(--accent),var(--accent2));
        color:#fff;display:grid;place-items:center;font-weight:700;font-size:20px}
  .brand h1{font-size:17px;margin:0}
  .brand small{color:var(--muted)}
  .search{margin:0 16px 10px;padding:10px 12px;border:1px solid var(--line);border-radius:10px;background:var(--bg);color:var(--text);outline:none}
  .search:focus{border-color:var(--accent)}
  .topics{overflow-y:auto;padding:0 10px 16px;flex:1}
  .topic{display:block;width:100%;text-align:left;border:0;background:none;color:var(--text);padding:9px 10px;border-radius:8px;
         cursor:pointer;font-size:14px}
  .topic:hover{background:var(--bot)}
  /* Main */
  main{flex:1;display:flex;flex-direction:column;min-width:0}
  header{padding:16px 24px;border-bottom:1px solid var(--line);background:var(--panel);display:flex;justify-content:space-between;align-items:center}
  header h2{margin:0;font-size:16px}
  header span{color:var(--muted);font-size:13px}
  #chat{flex:1;overflow-y:auto;padding:24px;display:flex;flex-direction:column;gap:14px;scroll-behavior:smooth}
  .msg{max-width:780px;padding:14px 18px;border-radius:16px;line-height:1.6;font-size:15px;animation:pop .25s ease}
  @keyframes pop{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
  .user{align-self:flex-end;background:var(--user);color:#fff;border-bottom-right-radius:4px}
  .bot{align-self:flex-start;background:var(--bot);border-bottom-left-radius:4px;width:100%}
  .bot h3{margin:0 0 10px;font-size:17px;color:var(--accent)}
  .bot .l{margin:2px 0}
  .bot .b{padding-left:18px;position:relative}
  .bot .b::before{content:"•";position:absolute;left:4px;color:var(--accent)}
  .bot .m{font-family:Consolas,"Courier New",monospace;background:var(--code);padding:3px 10px;border-radius:6px;margin:3px 0;font-size:14px;overflow-x:auto}
  .bot .k{font-weight:600;margin-top:10px}
  .bot .gap{height:8px}
  .sol{margin:0;padding:12px 14px;background:var(--code);border-radius:10px;overflow-x:auto;white-space:pre;
       font-family:Consolas,"Courier New",monospace;font-size:13.5px;line-height:1.5}
  .chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
  .chip{border:1px solid var(--line);background:var(--panel);color:var(--text);padding:7px 12px;border-radius:999px;cursor:pointer;font-size:13px}
  .chip:hover{border-color:var(--accent);color:var(--accent)}
  .label{font-size:12px;color:var(--muted);margin-top:12px}
  .typing span{display:inline-block;width:7px;height:7px;margin-right:4px;border-radius:50%;background:var(--muted);animation:b 1s infinite}
  .typing span:nth-child(2){animation-delay:.15s}.typing span:nth-child(3){animation-delay:.3s}
  @keyframes b{0%,60%,100%{transform:translateY(0)}30%{transform:translateY(-5px)}}
  /* Input */
  form{padding:16px 24px 20px;background:var(--panel);border-top:1px solid var(--line);display:flex;gap:10px}
  form input{flex:1;padding:14px 16px;border-radius:12px;border:1px solid var(--line);background:var(--bg);color:var(--text);font-size:15px;outline:none}
  form input:focus{border-color:var(--accent)}
  form button{padding:0 22px;border:0;border-radius:12px;color:#fff;font-weight:600;font-size:15px;cursor:pointer;
              background:linear-gradient(135deg,var(--accent),var(--accent2))}
  form button:hover{opacity:.92}
  @media (max-width:760px){ aside{display:none} #chat{padding:14px} }
</style>
</head>
<body>
<aside>
  <div class="brand"><div class="logo">Aλ</div><div><h1>Linear Algebra Bot</h1><small>Theory made simple</small></div></div>
  <input id="search" class="search" placeholder="Search topics...">
  <div id="topics" class="topics"></div>
</aside>
<main>
  <header><h2>Theory + numericals</h2><span id="count"></span></header>
  <div id="chat"></div>
  <form id="form">
    <input id="q" autocomplete="off" placeholder="Ask a question or type a numerical, e.g. inverse of [[2,1],[1,1]]" autofocus>
    <button type="submit">Send</button>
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
  const d = document.createElement('div'); d.className='msg bot';
  d.innerHTML = '<h3>Hello! 👋</h3><div class="l">I can explain linear algebra theory <b>and solve numericals step by step</b>. Type a question below, pick a topic from the left, or try one of these:</div>'+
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