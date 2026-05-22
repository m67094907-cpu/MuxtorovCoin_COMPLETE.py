#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║                   🪙 MuxtorovCoin ULTIMATE v2.0 🪙                       ║
║                                                                            ║
║          ONE FILE - Telegram Bot + Admin Panel + Everything!              ║
║                                                                            ║
║          COPY THIS FILE + RUN + DEPLOY = DONE! 🚀                        ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

import os, sqlite3, threading, asyncio, json
from datetime import datetime, timedelta
from functools import wraps

# Check dependencies
try:
    from flask import Flask, render_template_string, jsonify, request, session, redirect, url_for
    from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
    from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
except ImportError:
    print("❌ INSTALL: pip install python-telegram-bot flask")
    exit(1)

# ⚙️ SIZNING BARCHA MA'LUMOTLARINGIZ SHU YERDA:
BOT_TOKEN = '8771022334:AAFJP94DsiWZpGQYKIlk7eWpeZM-MFN6itQ'  # Bot api tokeningiz
ADMIN_ID = '8744500699'  # Telegram ID-ingiz (Admin panel login)
ADMIN_PASS = 'farrux_pass_2026'  # Admin panel maxfiy parolingiz

# Game Settings
CLICK = 1  
DAILY = 50  
REF = 10  

# Database initialization
def init_db():
    conn = sqlite3.connect('m.db')
    c = conn.cursor()
    c.execute('CREATE TABLE IF NOT EXISTS u(id INT PRIMARY KEY,n TEXT,c REAL,r INT,d TEXT,l TEXT,b INT)')
    c.execute('CREATE TABLE IF NOT EXISTS t(id INT PRIMARY KEY AUTOINCREMENT,u INT,ty TEXT,a REAL,d TEXT)')
    conn.commit()
    conn.close()

init_db()

# Flask App Setup
app = Flask(__name__)
app.config['SECRET_KEY'] = 'muxtorov_secret_xyz_2026'

def need_login(f):
    @wraps(f)
    def x(*a, **k):
        return redirect('/') if 'aid' not in session else f(*a, **k)
    return x

# ============ HTML TEMPLATES ============

LOGIN_HTML = '''<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width">
    <title>🪙 MuxtorovCoin Admin</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }
        .box {
            background: white;
            padding: 50px;
            border-radius: 15px;
            text-align: center;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            max-width: 400px;
            width: 100%;
        }
        .box h1 { color: #667eea; margin-bottom: 30px; font-size: 40px; }
        .box input { width: 100%; padding: 12px; margin: 10px 0; border: 2px solid #e0e0e0; border-radius: 8px; font-size: 16px; }
        .box input:focus { outline: none; border-color: #667eea; }
        .box button { width: 100%; padding: 12px; background: #667eea; color: white; border: none; border-radius: 8px; font-size: 16px; font-weight: bold; cursor: pointer; margin-top: 10px; }
        .box button:hover { transform: translateY(-2px); }
        .err { color: red; margin-top: 10px; }
    </style>
</head>
<body>
<div class="box">
    <h1>🪙 MuxtorovCoin</h1>
    <form method="POST">
        <input type="text" name="aid" placeholder="Telegram ID" required autofocus>
        <input type="password" name="p" placeholder="Password" required>
        <button type="submit">Login</button>
    </form>
    {% if e %}<p class="err">❌ {{ e }}</p>{% endif %}
</div>
</body>
</html>'''

DASH_HTML = '''<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width">
    <title>Admin Panel</title>
    <style>
        * { margin: 0; padding: 0; }
        body { font-family: 'Segoe UI'; background: #f5f5f5; padding: 20px; }
        .bar { background: white; padding: 20px; display: flex; justify-content: space-between; align-items: center; box-shadow: 0 5px 15px rgba(0,0,0,0.1); margin-bottom: 20px; border-radius: 10px; }
        .bar h1 { color: #667eea; }
        .bar button { background: #ff6b6b; color: white; border: none; padding: 10px 20px; border-radius: 5px; cursor: pointer; }
        .tabs { display: flex; gap: 10px; padding: 20px; background: white; box-shadow: 0 5px 15px rgba(0,0,0,0.1); margin-bottom: 20px; border-radius: 10px; flex-wrap: wrap; }
        .tabs button { padding: 10px 20px; border: none; background: #e0e0e0; border-radius: 5px; cursor: pointer; }
        .tabs button.act { background: #667eea; color: white; }
        .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 20px; margin-bottom: 30px; }
        .stat { background: white; padding: 20px; border-radius: 10px; text-align: center; box-shadow: 0 5px 15px rgba(0,0,0,0.1); }
        .stat h3 { color: #999; font-size: 12px; margin-bottom: 10px; }
        .stat .v { font-size: 28px; font-weight: bold; color: #667eea; }
        .sec { display: none; background: white; margin-bottom: 20px; padding: 20px; border-radius: 10px; box-shadow: 0 5px 15px rgba(0,0,0,0.1); }
        .sec.act { display: block; }
        table { width: 100%; border-collapse: collapse; }
        table th, table td { padding: 12px; text-align: left; border-bottom: 1px solid #e0e0e0; }
        table th { background: #f5f5f5; font-weight: 600; }
        .badge { display: inline-block; padding: 4px 8px; border-radius: 4px; font-size: 11px; font-weight: bold; }
        .b1 { background: #e3f2fd; color: #1976d2; }
        .b2 { background: #f3e5f5; color: #7b1fa2; }
        .b3 { background: #e8f5e9; color: #388e3c; }
        .act-btn { padding: 5px 10px; border: none; border-radius: 3px; cursor: pointer; font-size: 11px; color: white; margin-right: 5px; }
        .e { background: #4caf50; }
        .ban { background: #ff9800; }
        .m { display: none; position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.5); justify-content: center; align-items: center; z-index: 999; }
        .m.s { display: flex; }
        .mb { background: white; padding: 30px; border-radius: 10px; max-width: 500px; width: 90%; }
        .mf { display: flex; flex-direction: column; gap: 15px; }
        .mf input, .mf select { padding: 10px; border: 1px solid #e0e0e0; border-radius: 5px; }
        .mbtn { display: flex; gap: 10px; margin-top: 20px; }
        .mbtn button { flex: 1; padding: 10px; border: none; border-radius: 5px; cursor: pointer; font-weight: bold; }
        .s { background: #667eea; color: white; }
        .c { background: #e0e0e0; }
        .pag { display: flex; gap: 5px; margin-top: 20px; justify-content: center; flex-wrap: wrap; }
        .pag button { padding: 8px 12px; border: 1px solid #e0e0e0; background: white; border-radius: 5px; cursor: pointer; }
        .pag button.a { background: #667eea; color: white; border-color: #667eea; }
    </style>
</head>
<body>
<div style="max-width: 1400px; margin: 0 auto;">
    <div class="bar">
        <h1>📊 MuxtorovCoin Admin</h1>
        <button onclick="lo()">Logout</button>
    </div>
    <div class="tabs">
        <button class="act" onclick="t('d')">📊 Dashboard</button>
        <button onclick="t('u')">👥 Users</button>
        <button onclick="t('l')">🏆 Leaderboard</button>
        <button onclick="t('tx')">💰 Transactions</button>
    </div>
    <div id="d" class="sec act"><div class="stats" id="st"></div></div>
    <div id="u" class="sec"><h2>Users</h2><table><thead><tr><th>ID</th><th>Name</th><th>Coins</th><th>Ref</th><th>Actions</th></tr></thead><tbody id="ul"></tbody></table><div class="pag" id="up"></div></div>
    <div id="l" class="sec"><h2>Leaderboard</h2><table><thead><tr><th>Rank</th><th>Name</th><th>Coins</th></tr></thead><tbody id="ll"></tbody></table></div>
    <div id="tx" class="sec"><h2>Transactions</h2><table><thead><tr><th>User</th><th>Type</th><th>Amount</th><th>Date</th></tr></thead><tbody id="tl"></tbody></table><div class="pag" id="tp"></div></div>
</div>
<div id="em" class="m"><div class="mb"><h2>✏️ Edit</h2><div class="mf"><input type="hidden" id="ei"><input type="number" id="ec" value="0"><select id="ea"><option value="a">Add</option><option value="r">Remove</option></select><div class="mbtn"><button class="s" onclick="es()">Save</button><button class="c" onclick="cm('em')">Cancel</button></div></div></div></div>
<div id="bm" class="m"><div class="mb"><h2>🚫 Ban</h2><div class="mf"><input type="hidden" id="bi"><textarea id="br" placeholder="Reason" style="padding:10px;border:1px solid #e0e0e0;border-radius:5px"></textarea><div class="mbtn"><button class="s" style="background:#f44336" onclick="ban()">Ban</button><button class="c" onclick="cm('bm')">Cancel</button></div></div></div></div>
<script>
const A='/api';
function t(n){
    document.querySelectorAll('.sec').forEach(e=>e.classList.remove('act'));
    document.querySelectorAll('.tabs button').forEach(e=>e.classList.remove('act'));
    document.getElementById(n).classList.add('act');
    event.target.classList.add('act');
    if(n=='d')ld();else if(n=='u')lu();else if(n=='l')ll();else if(n=='tx')ltx();
}
function om(i){document.getElementById(i).classList.add('s');}
function cm(i){document.getElementById(i).classList.remove('s');}
function lo(){fetch(A+'/lo',{method:'POST'}).then(()=>{location='/'})}
async function ld(){
    let r=await fetch(A+'/d'),d=await r.json();
    document.getElementById('st').innerHTML=`
        <div class="stat"><h3>Users</h3><div class="v">${d.u}</div></div>
        <div class="stat"><h3>Coins</h3><div class="v">${d.c}</div></div>
        <div class="stat"><h3>TX</h3><div class="v">${d.tx}</div></div>
        <div class="stat"><h3>Today</h3><div class="v">${d.tdy}</div></div>
        <div class="stat"><h3>New</h3><div class="v">${d.n}</div></div>
        <div class="stat"><h3>Avg</h3><div class="v">${d.a}</div></div>
    `;
}
async function lu(p=1){
    let r=await fetch(A+'/u?p='+p),d=await r.json(),h='';
    d.us.forEach(x=>{h+=`<tr><td>${x.id}</td><td>@${x.n}</td><td><b>${x.c}</b></td><td>${x.r}</td><td><button class="act-btn e" onclick="eu(${x.id})">Edit</button><button class="act-btn ban" onclick="bu(${x.id})">Ban</button></td></tr>`});
    document.getElementById('ul').innerHTML=h;
    let pg='';for(let i=1;i<=d.pg;i++){pg+=`<button ${i==p?'class="a"':''} onclick="lu(${i})">${i}</button>`}
    document.getElementById('up').innerHTML=pg;
}
async function ll(){
    let r=await fetch(A+'/l'),d=await r.json(),h='',md=['🥇','🥈','🥉'];
    d.l.forEach(x=>{let m=x.r<=3?md[x.r-1]:x.r;h+=`<tr><td>${m}</td><td>@${x.n}</td><td><b>${x.c}</b></td></tr>`});
    document.getElementById('ll').innerHTML=h;
}
async function ltx(p=1){
    let r=await fetch(A+'/tx?p='+p),d=await r.json(),h='';
    d.t.forEach(x=>{let b=x.ty.includes('c')?'b1':x.ty.includes('r')?'b2':'b3';h+=`<tr><td>@${x.n}</td><td><span class="badge ${b}">${x.ty}</span></td><td><b>+${x.a}</b></td><td>${new Date(x.d).toLocaleString()}</td></tr>`});
    document.getElementById('tl').innerHTML=h;
    let pg='';for(let i=1;i<=d.pg;i++){pg+=`<button ${i==p?'class="a"':''} onclick="ltx(${i})">${i}</button>`}
    document.getElementById('tp').innerHTML=pg;
}
function eu(id){document.getElementById('ei').value=id;om('em');}
async function es(){
    let id=document.getElementById('ei').value,c=parseInt(document.getElementById('ec').value),a=document.getElementById('ea').value;
    await fetch(A+'/e/'+id,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({c,a})});
    alert('✅ Updated!');cm('em');lu();
}
function bu(id){document.getElementById('bi').value=id;om('bm');}
async function ban(){
    let id=document.getElementById('bi').value,r=document.getElementById('br').value;
    await fetch(A+'/b/'+id,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({r})});
    alert('✅ Banned!');cm('bm');lu();
}
window.addEventListener('load',ld);
</script>
</body>
</html>'''

# ============ FLASK ROUTES ============

@app.route('/', methods=['GET', 'POST'])
def login():
    e = None
    if request.method == 'POST':
        aid = request.form.get('aid')
        p = request.form.get('p')
        if aid == ADMIN_ID and p == ADMIN_PASS:
            session['aid'] = aid
            return redirect('/dash')
        e = "Wrong credentials!"
    return render_template_string(LOGIN_HTML, e=e)

@app.route('/dash')
@need_login
def dash():
    return render_template_string(DASH_HTML)

@app.route('/api/lo', methods=['POST'])
def api_logout():
    session.pop('aid', None)
    return jsonify({'ok': 1})

@app.route('/api/d')
@need_login
def api_dashboard():
    conn = sqlite3.connect('m.db')
    c = conn.cursor()
    c.execute('SELECT COUNT(*) FROM u')
    u = c.fetchone()[0]
    c.execute('SELECT SUM(c) FROM u')
    co = int(c.fetchone()[0] or 0)
    c.execute('SELECT COUNT(*) FROM t')
    tx = c.fetchone()[0]
    td = datetime.now().strftime('%Y-%m-%d')
    c.execute('SELECT COUNT(*) FROM t WHERE d LIKE ?', (f'{td}%',))
    tdy = c.fetchone()[0]
    c.execute('SELECT COUNT(*) FROM u WHERE d LIKE ?', (f'{td}%',))
    n = c.fetchone()[0]
    a = int(co / u) if u else 0
    conn.close()
    return jsonify({'u': u, 'c': co, 'tx': tx, 'tdy': tdy, 'n': n, 'a': a})

@app.route('/api/u')
@need_login
def api_users():
    p = request.args.get('p', 1, int)
    lim = 20
    off = (p - 1) * lim
    conn = sqlite3.connect('m.db')
    c = conn.cursor()
    c.execute('SELECT COUNT(*) FROM u')
    tot = c.fetchone()[0]
    c.execute('SELECT id,n,c,d,(SELECT COUNT(*) FROM u WHERE r=u.id)FROM u ORDER BY c DESC LIMIT ? OFFSET ?', (lim, off))
    us = []
    for uid, un, uc, ud, ur in c.fetchall():
        us.append({'id': uid, 'n': un or 'User', 'c': int(uc), 'd': ud, 'r': ur})
    conn.close()
    return jsonify({'us': us, 'pg': (tot + lim - 1) // lim})

@app.route('/api/l')
@need_login
def api_leaderboard():
    conn = sqlite3.connect('m.db')
    c = conn.cursor()
    c.execute('SELECT id,n,c,(SELECT COUNT(*) FROM u WHERE r=u.id)FROM u ORDER BY c DESC LIMIT 100')
    l = []
    for i, (uid, un, uc, ur) in enumerate(c.fetchall(), 1):
        l.append({'r': i, 'n': un or 'User', 'c': int(uc), 'ref': ur})
    conn.close()
    return jsonify({'l': l})

@app.route('/api/tx')
@need_login
def api_transactions():
    p = request.args.get('p', 1, int)
    lim = 50
    off = (p - 1) * lim
    conn = sqlite3.connect('m.db')
    c = conn.cursor()
    c.execute('SELECT COUNT(*) FROM t')
    tot = c.fetchone()[0]
    c.execute('SELECT t.u,u.n,t.ty,t.a,t.d FROM t LEFT JOIN u ON t.u=u.id ORDER BY t.d DESC LIMIT ? OFFSET ?', (lim, off))
    ts = []
    for tu, un, ty, a, td in c.fetchall():
        ts.append({'n': un or 'Unknown', 'ty': ty, 'a': int(a), 'd': td})
    conn.close()
    return jsonify({'t': ts, 'pg': (tot + lim - 1) // lim})

@app.route('/api/e/<int:id>', methods=['POST'])
@need_login
def api_edit(id):
    d = request.json
    cn = d.get('c', 0)
    ac = d.get('a', 'a')
    conn = sqlite3.connect('m.db')
    c = conn.cursor()
    if ac == 'a':
        c.execute('UPDATE u SET c=c+? WHERE id=?', (cn, id))
    else:
        c.execute('UPDATE u SET c=c-? WHERE id=?', (cn, id))
    c.execute('INSERT INTO t VALUES(NULL,?,?,?,?)', (id, f'admin_{ac}', cn, datetime.now().isoformat()))
    conn.commit()
    conn.close()
    return jsonify({'ok': 1})

@app.route('/api/b/<int:id>', methods=['POST'])
@need_login
def api_ban(id):
    conn = sqlite3.connect('m.db')
    c = conn.cursor()
    c.execute('UPDATE u SET b=1 WHERE id=?', (id,))
    c.execute('INSERT INTO t VALUES(NULL,?,?,?,?)', (id, 'banned', 0, datetime.now().isoformat()))
    conn.commit()
    conn.close()
    return jsonify({'ok': 1})

# ============ TELEGRAM BOT ============

async def start(u: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = u.effective_user.id
    un = u.effective_user.username or "User"
    ref = ctx.args[0] if ctx.args else None
    conn = sqlite3.connect('m.db')
    c = conn.cursor()
    c.execute('SELECT * FROM u WHERE id=?', (uid,))
    if not c.fetchone():
        c.execute('INSERT INTO u VALUES(?,?,?,?,?,?,?)', (uid, un, 0, ref, datetime.now().isoformat(), None, 0))
        conn.commit()
        if ref:
            try:
                c.execute('UPDATE u SET c=c+? WHERE id=?', (REF, int(ref)))
                c.execute('INSERT INTO t VALUES(NULL,?,?,?,?)', (int(ref), 'ref_bonus', REF, datetime.now().isoformat()))
                conn.commit()
            except:
                pass
    conn.close()
    kb = [[InlineKeyboardButton("🖱️ Click", callback_data='cl')], [InlineKeyboardButton("📊 Stats", callback_data='st')], [InlineKeyboardButton("👥 Referral", callback_data='rf')], [InlineKeyboardButton("💰 Daily", callback_data='da')]]
    await u.message.reply_text("🎉 **MuxtorovCoin!**\nBosing va coin top! 🪙", reply_markup=InlineKeyboardMarkup(kb), parse_mode='Markdown')

async def click(u: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = u.effective_user.id
    conn = sqlite3.connect('m.db')
    c = conn.cursor()
    c.execute('SELECT b FROM u WHERE id=?', (uid,))
    r = c.fetchone()
    if r and r[0]:
        await u.callback_query.answer("❌ Banned", show_alert=1)
        conn.close()
        return
    c.execute('UPDATE u SET c=c+? WHERE id=?', (CLICK, uid))
    c.execute('INSERT INTO t VALUES(NULL,?,?,?,?)', (uid, 'click', CLICK, datetime.now().isoformat()))
    c.execute('SELECT c FROM u WHERE id=?', (uid,))
    co = int(c.fetchone()[0])
    conn.commit()
    conn.close()
    await u.callback_query.answer(f"✅ +{CLICK} 🪙 {co}", show_alert=0)

async def stats(u: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = u.effective_user.id
    conn = sqlite3.connect('m.db')
    c = conn.cursor()
    c.execute('SELECT c FROM u WHERE id=?', (uid,))
    r = r = c.fetchone()
    if r:
        co = int(r[0])
        c.execute('SELECT COUNT(*) FROM u WHERE c>?', (co,))
        rk = c.fetchone()[0] + 1
        c.execute('SELECT COUNT(*) FROM u WHERE r=?', (uid,))
        rf = c.fetchone()[0]
        tx = f"📊 **Stats:**\n💰 Coins: {co}\n👥 Referrals: {rf}\n🏆 Rank: #{rk}"
    else:
        tx = "❌ Error"
    conn.close()
    kb = [[InlineKeyboardButton("⬅️ Back", callback_data='bk')]]
    await u.callback_query.edit_message_text(tx, reply_markup=InlineKeyboardMarkup(kb), parse_mode='Markdown')

async def referral(u: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = u.effective_user.id
    b = await ctx.bot.get_me()
    lk = f"https://t.me/{b.username}?start={uid}"
    tx = f"👥 **Referral Link:**\n\n`{lk}`\n\n+{REF} coins per friend!"
    kb = [[InlineKeyboardButton("⬅️ Back", callback_data='bk')]]
    await u.callback_query.edit_message_text(tx, reply_markup=InlineKeyboardMarkup(kb), parse_mode='Markdown')

async def daily_bonus(u: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = u.effective_user.id
    conn = sqlite3.connect('m.db')
    c = conn.cursor()
    c.execute('SELECT l FROM u WHERE id=?', (uid,))
    r = c.fetchone()
    if r and r[0]:
        lst = datetime.fromisoformat(r[0])
        if (datetime.now() - lst).days < 1:
            h = 24 - (datetime.now() - lst).seconds // 3600
            await u.callback_query.answer(f"⏳ Come back in {h}h", show_alert=1)
            conn.close()
            return
    c.execute('UPDATE u SET c=c+?,l=? WHERE id=?', (DAILY, datetime.now().isoformat(), uid))
    c.execute('INSERT INTO t VALUES(NULL,?,?,?,?)', (uid, 'daily', DAILY, datetime.now().isoformat()))
    conn.commit()
    conn.close()
    await u.callback_query.answer(f"🎁 +{DAILY} coins!", show_alert=1)

async def back(u: Update, ctx: ContextTypes.DEFAULT_TYPE):
    kb = [[InlineKeyboardButton("🖱️ Click", callback_data='cl')], [InlineKeyboardButton("📊 Stats", callback_data='st')], [InlineKeyboardButton("👥 Referral", callback_data='rf')], [InlineKeyboardButton("💰 Daily", callback_data='da')]]
    await u.callback_query.edit_message_text("🎉 **MuxtorovCoin**\n\nSelect:", reply_markup=InlineKeyboardMarkup(kb), parse_mode='Markdown')

def run_bot():
    b = Application.builder().token(BOT_TOKEN).build()
    b.add_handler(CommandHandler("start", start))
    b.add_handler(CallbackQueryHandler(click, pattern='^cl$'))
    b.add_handler(CallbackQueryHandler(stats, pattern='^st$'))
    b.add_handler(CallbackQueryHandler(referral, pattern='^rf$'))
    b.add_handler(CallbackQueryHandler(daily_bonus, pattern='^da$'))
    b.add_handler(CallbackQueryHandler(back, pattern='^bk$'))
    b.run_polling()

# ============ MAIN ============

if __name__ == '__main__':
    print("🪙 MuxtorovCoin STARTING... 🪙")
    print(f"✅ Admin Panel: http://localhost:5000")
    print(f"🔑 Login ID: {ADMIN_ID}")
    
    t = threading.Thread(target=run_bot, daemon=1)
    t.start()
    
    port = int(os.getenv('PORT', 5000))
    app.run(debug=False, host='0.0.0.0', port=port)