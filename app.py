from flask import Flask, request, redirect, session, render_template_string, url_for
import sqlite3, os, uuid
from pathlib import Path
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
app=Flask(__name__); app.secret_key=os.getenv('CARNIVAL_SECRET','local-demo-secret-change-before-hosting'); D=Path(__file__).parent; (D/'uploads').mkdir(exist_ok=True); DB=D/'carnival.db'
DATABASE_URL=os.getenv('DATABASE_URL'); STORAGE_URL=os.getenv('SUPABASE_URL'); STORAGE_KEY=os.getenv('SUPABASE_SERVICE_ROLE_KEY'); BUCKET=os.getenv('SUPABASE_BUCKET','carnival-media')
if DATABASE_URL:
 import psycopg
 from psycopg.rows import dict_row
 class Pg:
  def __init__(self): self.c=psycopg.connect(DATABASE_URL, row_factory=dict_row, sslmode='require')
  def __enter__(self): return self
  def __exit__(self,t,v,b): self.c.commit() if t is None else self.c.rollback(); self.c.close()
  def execute(self,q,args=()): return self.c.execute(q.replace('?','%s'),args)
  def executescript(self,s):
   for q in s.split(';'):
    if q.strip(): self.execute(q)
def db():
 if DATABASE_URL:return Pg()
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c
with db() as c: c.executescript('CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,name TEXT UNIQUE,pw TEXT,bio TEXT DEFAULT ""); CREATE TABLE IF NOT EXISTS posts(id INTEGER PRIMARY KEY,uid INTEGER,kind TEXT,title TEXT,caption TEXT,file TEXT); CREATE TABLE IF NOT EXISTS likes(uid INTEGER,pid INTEGER,UNIQUE(uid,pid)); CREATE TABLE IF NOT EXISTS comments(uid INTEGER,pid INTEGER,body TEXT); CREATE TABLE IF NOT EXISTS collabs(id INTEGER PRIMARY KEY,uid INTEGER,title TEXT,details TEXT);' if not DATABASE_URL else 'CREATE TABLE IF NOT EXISTS users(id BIGSERIAL PRIMARY KEY,name TEXT UNIQUE NOT NULL,pw TEXT NOT NULL,bio TEXT DEFAULT \'\'); CREATE TABLE IF NOT EXISTS posts(id BIGSERIAL PRIMARY KEY,uid BIGINT REFERENCES users(id),kind TEXT,title TEXT,caption TEXT,file TEXT); CREATE TABLE IF NOT EXISTS likes(uid BIGINT REFERENCES users(id),pid BIGINT REFERENCES posts(id),UNIQUE(uid,pid)); CREATE TABLE IF NOT EXISTS comments(id BIGSERIAL PRIMARY KEY,uid BIGINT REFERENCES users(id),pid BIGINT REFERENCES posts(id),body TEXT); CREATE TABLE IF NOT EXISTS collabs(id BIGSERIAL PRIMARY KEY,uid BIGINT REFERENCES users(id),title TEXT,details TEXT);')
def media_url(name):
 if name.startswith('http'): return name
 if STORAGE_URL and STORAGE_KEY:
  from supabase import create_client
  return create_client(STORAGE_URL,STORAGE_KEY).storage.from_(BUCKET).get_public_url(name)
 return url_for('files',name=name)
app.jinja_env.globals['media_url']=media_url
def page(body):
 with db() as c: u=c.execute('SELECT * FROM users WHERE id=?',(session.get('uid',-1),)).fetchone()
 return render_template_string('''<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>CARNIVAL</title><style>
*{box-sizing:border-box}body{margin:0;background:#fbf8f3;color:#281f29;font:15px Arial,sans-serif}header{padding:20px 6%;background:#fff;display:flex;gap:24px;align-items:center;flex-wrap:wrap;border-bottom:1px solid #eee}header nav{display:flex;gap:18px;flex:1;flex-wrap:wrap}a{color:#572d50;text-decoration:none}.logo{font-weight:bold;font-size:22px;letter-spacing:2px}main{max-width:1080px;margin:35px auto;padding:0 20px}.hero,.box{padding:34px;background:#f5e5e9;border-radius:12px;margin:18px 0}.hero small{color:#e75f8e;letter-spacing:2px}.hero h1{font:50px Georgia;margin:12px 0}.hero i{color:#e75f8e}.hero p{line-height:1.6}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:18px}.card{background:white;border:1px solid #eee;border-radius:10px;overflow:hidden}.card img,.card video{width:100%;height:220px;object-fit:cover;background:#eee}.card section{padding:15px}.card small{color:#8b7488}.card h3{margin-bottom:6px}.box{max-width:520px;margin:40px auto;background:white;border:1px solid #eee}.box form{display:grid;gap:12px}.box input,.box textarea,.card input{padding:11px;border:1px solid #ddd;border-radius:5px;font:inherit}.btn,button{display:inline-block;background:#572d50;color:white;border:0;padding:12px 17px;border-radius:22px;cursor:pointer}footer{text-align:center;padding:25px;color:#888;border-top:1px solid #eee;margin-top:60px}@media(max-width:600px){header nav{order:3;width:100%}.hero h1{font-size:40px}}
header{position:sticky;top:0;z-index:5;box-shadow:0 3px 16px #36213a0b}header nav{gap:8px}header nav a{padding:9px 12px;border-radius:20px;color:#665d6a;font-size:13px;transition:.2s}header nav a:hover{background:#f8e8ee;color:#9d3f63}.logo{color:#572d50}main{padding-bottom:24px}.hero{min-height:285px;padding:46px 7%;background:radial-gradient(circle at 85% 20%,#efd1dc 0 11%,transparent 11.5%),linear-gradient(120deg,#f8e9ed,#f3edf5);box-shadow:0 12px 30px #562d5010}.hero h1{font-size:54px;line-height:1.06}.hero p{max-width:480px;color:#716772}.card{box-shadow:0 7px 20px #37263a0c;transition:transform .2s,box-shadow .2s}.card:hover{transform:translateY(-3px);box-shadow:0 12px 26px #37263a18}.card section{padding:18px}.card h3{font-family:Georgia,serif;font-size:21px}.btn,button{transition:transform .15s,background .15s}.btn:hover,button:hover{background:#e75f8e;transform:translateY(-1px)}.box{box-shadow:0 10px 28px #37263a0d}.box input:focus,.box textarea:focus,.card input:focus{outline:2px solid #e9a7bc;border-color:transparent}footer{font-size:13px}
body{background:#11171b;color:#edf5f3}header{background:#182126;border-bottom:1px solid #2c3a3e;box-shadow:0 4px 20px #080c0f99}header nav a{color:#c2d0d0}header nav a:hover{background:#263d3b;color:#a8efdb}.logo{color:#a8efdb}a{color:#9bdacb}main{color:#edf5f3}.hero{background:radial-gradient(circle at 85% 20%,#38564f 0 11%,transparent 11.5%),linear-gradient(120deg,#1d3035,#202831);box-shadow:0 14px 36px #080c0f99}.hero h1,.hero h2{color:#f4faf8}.hero i{color:#92e2cd}.hero p{color:#c2d0d0}.hero small{color:#92e2cd}.card,.box{background:#1b252b;border-color:#2d3b40;color:#edf5f3;box-shadow:0 8px 24px #080c0f99}.card small,small{color:#b3c4c4}.card p,.box p{color:#c2d0d0}.card img,.card video{background:#253238}.box input,.box textarea,.card input{background:#121a1e;color:#f0f7f5;border-color:#405257}.box input::placeholder,.box textarea::placeholder,.card input::placeholder{color:#94a8a8}.btn,button{background:#267f70;color:#f3fffb}.btn:hover,button:hover{background:#36a58f}.card h3{color:#e7f6f1}footer{color:#acbdbc;border-color:#2d3b40}header>a:not(.logo){color:#b7d9d0}.box input:focus,.box textarea:focus,.card input:focus{outline:2px solid #64cbb3;border-color:transparent}
</style></head><body><header><a class="logo" href="/">CARNIVAL ✦</a><nav><a href="/">Home</a><a href="/post">Post</a><a href="/films">Films upload</a><a href="/publish">Publish</a><a href="/collaborate">Collaborate</a><a href="/profile">Profile</a></nav>{% if user %}<a href="/logout">@{{user.name}} · Log out</a>{% else %}<a href="/login">Log in</a><a href="/register">Join</a>{% endif %}</header><main>{{content|safe}}</main><footer>Stories made together · CARNIVAL</footer></body></html>''',content=body,user=u)
@app.get('/')
def home():
 with db() as c: ps=c.execute('SELECT posts.*,name,(SELECT COUNT(*) FROM likes WHERE pid=posts.id) AS like_count FROM posts JOIN users ON users.id=uid ORDER BY posts.id DESC').fetchall()
 with db() as c:
  ps=[dict(p) for p in ps]
  for p in ps:p['comments']=c.execute('SELECT comments.body,users.name FROM comments JOIN users ON users.id=comments.uid WHERE pid=?',(p['id'],)).fetchall()
 with db() as c: u=c.execute('SELECT * FROM users WHERE id=?',(session.get('uid',-1),)).fetchone()
 return page(render_template_string('''<section class="hero"><small>A STAGE FOR EVERY STORY</small><h1>Small films.<br><i>Big feelings.</i></h1><p>Discover independent short films, meet the makers, and share what you create.</p><a class="btn" href="/films">Upload a film ↗</a></section><h2>Community feed</h2><div class="grid">{% for p in posts %}<article class="card">{% if p.kind=='film' %}<video controls src="{{media_url(p.file)}}"></video>{% else %}<img src="{{media_url(p.file)}}" alt="{{p.title}}">{% endif %}<section><small>@{{p.name}} · {{p.kind}}</small><h3>{{p.title}}</h3><p>{{p.caption}}</p><form method="post" action="/like/{{p.id}}"><button>♥ {{p.like_count}} likes</button></form>{% for c in p.comments %}<p><b>@{{c.name}}</b> {{c.body}}</p>{% endfor %}<form method="post" action="/comment/{{p.id}}"><input name="body" placeholder="Comment" required><button>↗</button></form></section></article>{% else %}<p>Be the first to share a story!</p>{% endfor %}</div>''',posts=ps,media_url=media_url))
@app.route('/register',methods=['GET','POST'])
def register():
 if request.method=='POST':
  try:
   with db() as c: c.execute('INSERT INTO users(name,pw) VALUES(?,?)',(request.form['name'],generate_password_hash(request.form['pw']))); session['uid']=c.execute('SELECT id FROM users WHERE name=?',(request.form['name'],)).fetchone()['id']
   return redirect('/')
  except Exception: pass
 return page('<div class="box"><h1>Create account</h1><form method="post"><input name="name" placeholder="Username"><input name="pw" type="password" placeholder="Password"><button>Join</button></form></div>')
@app.route('/login',methods=['GET','POST'])
def login():
 if request.method=='POST':
  with db() as c: u=c.execute('SELECT * FROM users WHERE name=?',(request.form['name'],)).fetchone()
  if u and check_password_hash(u['pw'],request.form['pw']): session['uid']=u['id']; return redirect('/')
 return page('<div class="box"><h1>Log in</h1><form method="post"><input name="name" placeholder="Username"><input name="pw" type="password" placeholder="Password"><button>Log in</button></form></div>')
@app.get('/logout')
def logout(): session.clear(); return redirect('/')
def upload(kind):
 if not session.get('uid'): return redirect('/login')
 if request.method=='POST':
  f=request.files['file']; name=str(session['uid'])+'_'+uuid.uuid4().hex+'_'+secure_filename(f.filename)
  if STORAGE_URL and STORAGE_KEY:
   from supabase import create_client
   create_client(STORAGE_URL,STORAGE_KEY).storage.from_(BUCKET).upload(path=name,file=f.read(),file_options={'content-type':f.mimetype or 'application/octet-stream','upsert':'false'})
  else: f.save(D/'uploads'/name)
  with db() as c:c.execute('INSERT INTO posts(uid,kind,title,caption,file) VALUES(?,?,?,?,?)',(session['uid'],kind,request.form['title'],request.form.get('caption',''),name))
  return redirect('/')
 return page(f'<div class="box"><h1>{kind.title()} upload</h1><form method="post" enctype="multipart/form-data"><input name="title" placeholder="Title" required><textarea name="caption" placeholder="Caption"></textarea><input type="file" name="file" required><button>Publish</button></form></div>')
@app.route('/films',methods=['GET','POST'])
def films(): return upload('film')
@app.route('/post',methods=['GET','POST'])
def post(): return upload('photo')
@app.post('/like/<int:p>')
def like(p):
 if session.get('uid'):
  with db() as c:c.execute('INSERT INTO likes VALUES(?,?) ON CONFLICT DO NOTHING',(session['uid'],p))
 return redirect('/')
@app.post('/comment/<int:p>')
def comment(p):
 if session.get('uid'):
  with db() as c:c.execute('INSERT INTO comments(uid,pid,body) VALUES(?,?,?)',(session['uid'],p,request.form['body'][:500]))
 return redirect('/')
@app.route('/collaborate',methods=['GET','POST'])
def collaborate():
 if request.method=='POST' and session.get('uid'):
  with db() as c:c.execute('INSERT INTO collabs(uid,title,details) VALUES(?,?,?)',(session['uid'],request.form['title'],request.form['details']))
 with db() as c: items=c.execute('SELECT collabs.*,name FROM collabs JOIN users ON users.id=uid').fetchall()
 return page(render_template_string('<h1>Collaborate</h1>{% for i in items %}<div class="box"><h2>{{i.title}}</h2><p>{{i.details}}</p><small>@{{i.name}}</small></div>{% endfor %}<div class="box"><form method="post"><input name="title" placeholder="Call title" required><textarea name="details" placeholder="Project details" required></textarea><button>Post call</button></form></div>',items=items))
@app.get('/publish')
def publish(): return page('<div class="hero"><h1>Your film deserves an audience.</h1><p>Share your work and find your people.</p><a href="/films">Upload a film ↗</a></div>')
@app.route('/profile',methods=['GET','POST'])
def profile():
 if not session.get('uid'): return redirect('/login')
 with db() as c:
  if request.method=='POST': c.execute('UPDATE users SET bio=? WHERE id=?',(request.form['bio'],session['uid']))
  u=c.execute('SELECT * FROM users WHERE id=?',(session['uid'],)).fetchone(); ps=c.execute('SELECT * FROM posts WHERE uid=?',(session['uid'],)).fetchall()
 return page(render_template_string('<div class="box"><h1>@{{u.name}}</h1><p>{{u.bio}}</p><form method="post"><textarea name="bio" placeholder="Bio">{{u.bio}}</textarea><button>Save bio</button></form></div><h2>Your posts</h2><div class="grid">{% for p in ps %}<article class="card"><a href="{{media_url(p.file)}}">{{p.title}}</a></article>{% endfor %}</div>',u=u,ps=ps))
@app.get('/uploads/<name>')
def files(name):
 from flask import send_from_directory
 return send_from_directory(D/'uploads',name)
if __name__=='__main__': app.run(debug=True)
