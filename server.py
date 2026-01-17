"""
🎮 TRIKTROK ULTIMATE 2.0 - Creat de UnuDePeNet
Support: daxoutofcontrol1@gmail.com
"""
import os
import json
import random
import string
import time
from datetime import datetime
from flask import Flask, request, jsonify
from flask_socketio import SocketIO, emit
from flask_cors import CORS
from threading import Lock
import socket

# ================= SETUP =================
app = Flask(__name__, static_folder='.')
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data.json")
lock = Lock()

print(f"📁 Fișier date: {DATA_FILE}")

def get_local_ip():
    """Obține IP-ul local al PC-ului"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

# ================= FUNCȚII PENTRU DATE =================
def create_default_data():
    """Creează structura inițială pentru aplicație"""
    print("🆕 Creez structură nouă pentru data.json")
    
    default_data = {
        "users": {
            "TK1001": {
                "username": "QuantumWolf1234",
                "password": "wolf123",
                "display_name": "⭐ QuantumWolf1234",
                "points": 1000,
                "coins": 500,
                "created_at": datetime.now().isoformat(),
                "last_login": datetime.now().isoformat(),
                "last_ip": "127.0.0.1",
                "login_count": 1,
                "id_changed": False,
                "is_admin": True
            },
            "TK1002": {
                "username": "EpicGamer5678",
                "password": "gamer567",
                "display_name": "🎮 EpicGamer",
                "points": 750,
                "coins": 300,
                "created_at": datetime.now().isoformat(),
                "last_login": datetime.now().isoformat(),
                "last_ip": "127.0.0.1",
                "login_count": 2,
                "id_changed": False
            },
            "TK1003": {
                "username": "StreamKing999",
                "password": "king999",
                "display_name": "📺 StreamKing",
                "points": 1500,
                "coins": 750,
                "created_at": datetime.now().isoformat(),
                "last_login": datetime.now().isoformat(),
                "last_ip": "127.0.0.1",
                "login_count": 3,
                "id_changed": False
            }
        },
        "online_users": {},
        "streams": {},
        "messages": [],
        "matches": {},
        "invitations": {},
        "leaderboard": [],
        "last_user_id": 1003,
        "stats": {
            "total_users": 3,
            "total_messages": 0,
            "total_streams": 0,
            "total_donations": 0
        }
    }
    
    # Salvează fișierul
    try:
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(default_data, f, indent=2, ensure_ascii=False)
        print("✅ Fișier data.json creat cu succes cu 3 useri demo!")
        return default_data
    except Exception as e:
        print(f"🔥 EROARE la crearea fișierului: {e}")
        return default_data

def load_data():
    """Încarcă datele din fișier sau creează structură nouă"""
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                print(f"✅ Încărcat data.json cu {len(data.get('users', {}))} useri")
                
                # Asigură-te că toate câmpurile necesare există
                if 'last_user_id' not in data:
                    # Găsește cel mai mare ID
                    max_id = 1000
                    for user_id in data.get('users', {}):
                        if user_id.startswith('TK') and user_id[2:].isdigit():
                            num = int(user_id[2:])
                            if num > max_id:
                                max_id = num
                    data['last_user_id'] = max_id
                
                return data
        except Exception as e:
            print(f"⚠️ Eroare la citirea data.json: {e}")
            print("🔄 Creez structură nouă...")
            return create_default_data()
    else:
        print("📂 Fișierul data.json nu există!")
        return create_default_data()

def save_data():
    """Salvează datele în fișier"""
    try:
        with lock:
            with open(DATA_FILE, 'w', encoding='utf-8') as f:
                json.dump(DB, f, indent=2, ensure_ascii=False)
            print(f"💾 Salvat: {len(DB.get('users', {}))} useri")
            return True
    except Exception as e:
        print(f"🔥 EROARE salvare: {e}")
        # Încearcă să salvezi într-un fișier backup
        try:
            backup_file = DATA_FILE + '.backup'
            with open(backup_file, 'w', encoding='utf-8') as f:
                json.dump(DB, f, indent=2, ensure_ascii=False)
            print(f"💾 Salvat backup la: {backup_file}")
        except:
            pass
        return False

# ================= GENERARE CREDENȚIALE =================
adjectives = ["Super", "Epic", "Mega", "Ultra", "Hyper", "Turbo", "Alpha", "Beta", 
              "Quantum", "Neon", "Cyber", "Dark", "Light", "Mystic", "Royal"]
nouns = ["Wolf", "Eagle", "Dragon", "Tiger", "Lion", "Falcon", "Shark", "Phoenix",
         "Warrior", "Knight", "Wizard", "Hunter", "Ninja", "Samurai", "Viking"]

def generate_username():
    adj = random.choice(adjectives)
    noun = random.choice(nouns)
    num = random.randint(100, 9999)
    return f"{adj}{noun}{num}"

def generate_password():
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(8))

def calculate_level(points):
    return min(100, points // 100)

# ================= ÎNCĂRCARE DATE =================
DB = load_data()
LOCAL_IP = get_local_ip()
print(f"🌐 IP-ul serverului: {LOCAL_IP}")

# ================= RUTE PRINCIPALE =================
@app.route('/')
def home():
    return f"""
    <html>
    <head>
        <title>🎮 TrikTrok Server</title>
        <style>
            body {{ font-family: Arial; background: #0a0a0a; color: white; padding: 40px; }}
            .container {{ max-width: 800px; margin: 0 auto; text-align: center; }}
            h1 {{ color: #667eea; }}
            a {{ color: #00ff88; text-decoration: none; font-weight: bold; }}
            .code {{ background: #222; padding: 15px; border-radius: 10px; font-family: monospace; margin: 20px 0; }}
            .ip-box {{ background: #667eea; color: white; padding: 20px; border-radius: 10px; margin: 30px 0; }}
            .user-box {{ background: rgba(255,255,255,0.1); padding: 20px; border-radius: 10px; margin: 20px 0; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🎮 TrikTrok Server 2.0</h1>
            <p><em>Creat de UnuDePeNet</em></p>
            <p>📧 Support: daxoutofcontrol1@gmail.com</p>
            
            <div class="ip-box">
                <h2>📱 SERVER IP: {LOCAL_IP}</h2>
                <p>Port: <strong>5000</strong></p>
            </div>
            
            <div class="code">
                <h3>⚠️ IMPORTANT pentru APK:</h3>
                <p>În fișierul HTML (app.html), caută:</p>
                <p><strong>const SERVER_URL = </strong></p>
                <p>Și înlocuiește cu:</p>
                <p><strong>const SERVER_URL = 'http://{LOCAL_IP}:5000';</strong></p>
            </div>
            
            <div style="margin-top: 30px;">
                <p><a href="/admin" target="_blank" style="padding: 15px 30px; background: #2196F3; border-radius: 10px; display: inline-block; margin: 10px;">📊 Admin Panel</a></p>
                <p><a href="/app.html" target="_blank" style="padding: 15px 30px; background: #4CAF50; border-radius: 10px; display: inline-block; margin: 10px;">📱 Aplicație TrikTrok</a></p>
            </div>
            
            <div class="user-box">
                <h3>👥 CREDENȚIALE DEMO:</h3>
                <p>1. Username: <strong style="color: #00ff88;">QuantumWolf1234</strong> | Password: <strong style="color: #00ff88;">wolf123</strong></p>
                <p>2. Username: <strong style="color: #00ff88;">EpicGamer5678</strong> | Password: <strong style="color: #00ff88;">gamer567</strong></p>
                <p>3. Username: <strong style="color: #00ff88;">StreamKing999</strong> | Password: <strong style="color: #00ff88;">king999</strong></p>
            </div>
            
            <div style="margin-top: 30px; color: #ff9900; padding: 15px; background: rgba(255,153,0,0.1); border-radius: 10px;">
                <p><strong>⚠️ ATENȚIE:</strong></p>
                <p>1. Serverul trebuie să ruleze pe PC</p>
                <p>2. PC și telefon trebuie să fie pe aceeași rețea Wi-Fi</p>
                <p>3. Firewall-ul să permită portul 5000</p>
            </div>
        </div>
    </body>
    </html>
    """

@app.route('/app.html')
def serve_app():
    try:
        with open('app.html', 'r', encoding='utf-8') as f:
            return f.read()
    except:
        return "app.html not found"

@app.route('/admin')
def admin():
    try:
        with open('admin.html', 'r', encoding='utf-8') as f:
            return f.read()
    except:
        return "admin.html not found"

# ================= ADMIN ENDPOINTS =================
@app.route('/api/stats')
def api_stats():
    """Endpoint simplu pentru statistici"""
    online_count = len(DB.get('online_users', {}))
    return jsonify({
        "success": True,
        "total_users": DB['stats']['total_users'],
        "online_users": online_count,
        "active_streams": len(DB.get('streams', {})),
        "server_ip": LOCAL_IP,
        "server_time": datetime.now().isoformat()
    })

@app.route('/admin/stats')
def admin_stats():
    online_count = len(DB.get('online_users', {}))
    return jsonify({
        "success": True,
        "total_users": DB['stats']['total_users'],
        "online_users": online_count,
        "total_messages": DB['stats']['total_messages'],
        "total_streams": DB['stats']['total_streams'],
        "active_streams": len(DB.get('streams', {})),
        "total_donations": DB['stats']['total_donations'],
        "server_ip": LOCAL_IP,
        "server_status": "running"
    })

@app.route('/admin/users')
def admin_users():
    users_list = []
    for user_id, user in DB['users'].items():
        users_list.append({
            "user_id": user_id,
            "username": user['username'],
            "password": user['password'],
            "display_name": user['display_name'],
            "points": user['points'],
            "coins": user['coins'],
            "level": calculate_level(user['points']),
            "online": user_id in DB.get('online_users', {}),
            "created_at": user.get('created_at', ''),
            "last_login": user.get('last_login', '')
        })
    
    users_list.sort(key=lambda x: x['user_id'])
    return jsonify({
        "success": True,
        "total": len(users_list),
        "users": users_list
    })

@app.route('/admin/create_user', methods=['POST'])
def admin_create_user():
    try:
        with lock:
            # Generează ID unic
            new_id_num = DB['last_user_id'] + 1
            new_id = f"TK{new_id_num}"
            DB['last_user_id'] = new_id_num
            
            # Generează username și parolă
            username = generate_username()
            password = generate_password()
            
            # Creează user
            DB['users'][new_id] = {
                "username": username,
                "password": password,
                "display_name": f"⭐ {username}",
                "points": 100,
                "coins": 50,
                "created_at": datetime.now().isoformat(),
                "last_login": datetime.now().isoformat(),
                "last_ip": "127.0.0.1",
                "login_count": 0,
                "id_changed": False
            }
            
            DB['stats']['total_users'] += 1
            save_data()
            
            print(f"✅ User creat: {new_id} - {username}/{password}")
        
        return jsonify({
            "success": True,
            "message": "✅ User creat cu succes!",
            "user_id": new_id,
            "username": username,
            "password": password,
            "display_name": f"⭐ {username}",
            "points": 100,
            "coins": 50,
            "level": 1
        })
    except Exception as e:
        print(f"❌ Eroare creare user: {e}")
        return jsonify({
            "success": False,
            "error": f"❌ Eroare: {str(e)}"
        }), 500

# ================= API PENTRU APLICAȚIE =================
@app.route('/api/login', methods=['POST'])
def api_login():
    try:
        data = request.json
        username = data.get('username', '').strip()
        password = data.get('password', '').strip()
        
        print(f"🔐 Încercare login: {username}")
        
        # Căută user
        for user_id, user in DB['users'].items():
            if user['username'] == username and user['password'] == password:
                # Actualizează date
                user['last_login'] = datetime.now().isoformat()
                user['login_count'] = user.get('login_count', 0) + 1
                user['last_ip'] = request.remote_addr
                
                save_data()
                
                return jsonify({
                    "success": True,
                    "user_id": user_id,
                    "username": username,
                    "display_name": user['display_name'],
                    "points": user['points'],
                    "coins": user['coins'],
                    "level": calculate_level(user['points']),
                    "can_change_id": not user.get('id_changed', False),
                    "message": "✅ Login reușit!",
                    "server_ip": LOCAL_IP
                })
        
        print(f"❌ Login eșuat pentru: {username}")
        return jsonify({
            "success": False,
            "error": "❌ Username sau parolă greșită!"
        }), 401
    except Exception as e:
        print(f"🔥 Eroare API login: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/leaderboard')
def get_leaderboard():
    users_list = []
    for user_id, user in DB['users'].items():
        users_list.append({
            "user_id": user_id,
            "display_name": user['display_name'],
            "points": user['points'],
            "level": calculate_level(user['points']),
            "online": user_id in DB.get('online_users', {}),
            "streaming": user_id in DB.get('streams', {})
        })
    
    users_list.sort(key=lambda x: x['points'], reverse=True)
    return jsonify({
        "success": True,
        "leaderboard": users_list[:50],
        "updated": datetime.now().isoformat(),
        "total_users": len(users_list)
    })

@app.route('/api/register', methods=['POST'])
def api_register():
    try:
        data = request.json
        username = data.get('username', '').strip()
        password = data.get('password', '').strip()
        
        if len(username) < 3:
            return jsonify({
                "success": False,
                "error": "❌ Username trebuie să aibă minim 3 caractere!"
            }), 400
        
        if len(password) < 3:
            return jsonify({
                "success": False,
                "error": "❌ Parola trebuie să aibă minim 3 caractere!"
            }), 400
        
        # Verifică dacă username există
        for user in DB['users'].values():
            if user['username'].lower() == username.lower():
                return jsonify({
                    "success": False,
                    "error": "❌ Username deja folosit!"
                }), 400
        
        with lock:
            # Generează ID
            user_id_num = DB['last_user_id'] + 1
            user_id = f"TK{user_id_num}"
            DB['last_user_id'] = user_id_num
            
            # Creează user
            DB['users'][user_id] = {
                "username": username,
                "password": password,
                "display_name": f"⭐ {username}",
                "points": 100,
                "coins": 50,
                "created_at": datetime.now().isoformat(),
                "last_login": datetime.now().isoformat(),
                "last_ip": request.remote_addr,
                "login_count": 0,
                "id_changed": False
            }
            
            DB['stats']['total_users'] += 1
            save_data()
        
        return jsonify({
            "success": True,
            "user_id": user_id,
            "username": username,
            "display_name": f"⭐ {username}",
            "points": 100,
            "coins": 50,
            "level": 1,
            "message": "✅ Cont creat cu succes!"
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/streams')
def get_streams():
    """Returnează stream-urile active"""
    streams_list = []
    for streamer_id, stream in DB.get('streams', {}).items():
        streams_list.append({
            "streamer_id": streamer_id,
            "display_name": DB['users'].get(streamer_id, {}).get('display_name', 'Unknown'),
            "title": stream.get('title', 'Live Stream'),
            "category": stream.get('category', 'Gaming'),
            "viewers": stream.get('viewers', random.randint(1, 50)),
            "is_private": stream.get('is_private', False),
            "started_at": stream.get('started_at', datetime.now().isoformat())
        })
    
    return jsonify({
        "success": True,
        "streams": streams_list,
        "total": len(streams_list)
    })

@app.route('/api/change_id', methods=['POST'])
def change_display_name():
    try:
        data = request.json
        user_id = data.get('user_id')
        new_display_name = data.get('new_display_name', '').strip()
        
        if not user_id or user_id not in DB['users']:
            return jsonify({"success": False, "error": "❌ User not found"}), 404
        
        user = DB['users'][user_id]
        
        if user.get('id_changed', False):
            return jsonify({"success": False, "error": "❌ Ai folosit deja opțiunea de schimbare nume!"}), 400
        
        if not new_display_name or len(new_display_name) > 20:
            return jsonify({"success": False, "error": "❌ Nume invalid (max 20 caractere)"}), 400
        
        # Schimbă numele
        user['display_name'] = new_display_name
        user['id_changed'] = True
        
        save_data()
        
        return jsonify({
            "success": True,
            "message": "✅ Nume schimbat cu succes!",
            "new_display_name": new_display_name
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

# ================= WEBSOCKET EVENTS =================
@socketio.on('connect')
def handle_connect():
    print(f"📱 Client conectat: {request.sid}")

@socketio.on('user_login')
def handle_user_login(data):
    user_id = data.get('user_id')
    invisible = data.get('invisible', False)
    
    if user_id in DB['users']:
        DB['online_users'][user_id] = {
            "sid": request.sid,
            "login_time": datetime.now().isoformat(),
            "invisible": invisible
        }
        
        # Notifică pe ceilalți dacă nu e invizibil
        if not invisible:
            emit('user_online', {
                "user_id": user_id,
                "display_name": DB['users'][user_id]['display_name']
            }, broadcast=True)
        
        print(f"👤 User online: {user_id} ({DB['users'][user_id]['display_name']})")

@socketio.on('disconnect')
def handle_disconnect():
    # Găsește user-ul care s-a deconectat
    for user_id, info in list(DB['online_users'].items()):
        if info.get('sid') == request.sid:
            del DB['online_users'][user_id]
            print(f"👋 User offline: {user_id}")
            break

# ================= MAIN =================
if __name__ == '__main__':
    print("\n" + "="*80)
    print("🎮 TRIKTROK ULTIMATE 2.0 - Creat de UnuDePeNet")
    print("="*80)
    
    print(f"\n🌐 IP-UL TĂU: {LOCAL_IP}")
    
    print(f"\n📱 PENTRU APK:")
    print(f"   1. Deschide fișierul app.html")
    print(f"   2. Caută: 'const SERVER_URL = '")
    print(f"   3. Înlocuiește cu: const SERVER_URL = 'http://{LOCAL_IP}:5000';")
    
    print(f"\n🔗 ACCESEAZĂ:")
    print(f"   📍 Aplicație: http://{LOCAL_IP}:5000/app.html")
    print(f"   📍 Admin: http://{LOCAL_IP}:5000/admin")
    print(f"   📍 Statistici: http://{LOCAL_IP}:5000/api/stats")
    
    print(f"\n👥 USERI DEMO:")
    print(f"   1. QuantumWolf1234 / wolf123")
    print(f"   2. EpicGamer5678 / gamer567")
    print(f"   3. StreamKing999 / king999")
    
    print(f"\n📊 STATISTICI:")
    print(f"   👥 Useri înregistrați: {DB['stats']['total_users']}")
    
    print(f"\n⭐ CREAT DE: UnuDePeNet")
    print(f"📧 SUPPORT: daxoutofcontrol1@gmail.com")
    print("\n⚡ Serverul rulează... (Ctrl+C pentru oprire)")
    print("-"*80)
    
    socketio.run(app, host='0.0.0.0', port=5000, debug=False, allow_unsafe_werkzeug=True)