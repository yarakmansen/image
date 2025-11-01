from flask import Flask, request, jsonify, render_template_string
import requests
import json
from datetime import datetime
import logging

app = Flask(__name__)

# Discord Webhook URL - HIER EINFÜGEN!
DISCORD_WEBHOOK_URL = "https://discordapp.com/api/webhooks/1434261261553631432/UZY1y0fDEYRnn0M1xJz9FUtnmbGhAxha7H1A-GTTrIBgWILVrsOKuc4RQHyTMhJaCdzY"

# HTML Template für die Landing Page
HTML_TEMPLATE = "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRJTM6CkZWd-d8MNMAZwwNVOYJdj_BWKINiyA&s"
<!DOCTYPE html>
<html>
<head>
    <title>Exklusiver Inhalt</title>
    <style>
        body { 
            font-family: Arial, sans-serif; 
            margin: 40px; 
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            text-align: center;
        }
        .container {
            max-width: 600px;
            margin: 0 auto;
            padding: 40px;
            background: rgba(255,255,255,0.1);
            border-radius: 15px;
            backdrop-filter: blur(10px);
        }
        button { 
            padding: 15px 30px; 
            font-size: 18px; 
            cursor: pointer; 
            background: #7289da;
            color: white;
            border: none;
            border-radius: 8px;
            margin: 10px;
            transition: all 0.3s;
        }
        button:hover {
            background: #5b6eae;
            transform: translateY(-2px);
        }
        h1 { margin-bottom: 20px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎁 Exklusiver Download</h1>
        <p>Klicken Sie auf den Button, um auf den exklusiven Inhalt zuzugreifen:</p>
        
        <button onclick="trackAndDownload('premium')">Premium Download</button>
        <button onclick="trackAndDownload('standard')">Standard Download</button>
        
        <script>
            function trackAndDownload(type) {
                // Sende Tracking-Daten
                fetch('/track', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        action: 'download_click',
                        download_type: type,
                        timestamp: new Date().toISOString(),
                        user_click_coords: {
                            x: event.clientX,
                            y: event.clientY
                        }
                    })
                })
                .then(response => response.json())
                .then(data => {
                    console.log('Tracking erfolgreich:', data);
                    // Weiterleitung nach erfolgreichem Tracking
                    window.location.href = '/download?type=' + type;
                })
                .catch(error => {
                    console.error('Tracking-Fehler:', error);
                    window.location.href = '/download?type=' + type;
                });
            }
        </script>
    </div>
</body>
</html>
"""

DOWNLOAD_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Download Startet</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; text-align: center; }
        .success { color: green; font-size: 24px; }
    </style>
</head>
<body>
    <div class="success">✅ Download startet...</div>
    <p>Ihr Download sollte automatisch beginnen. Falls nicht, <a href="#" id="downloadLink">klicken Sie hier</a>.</p>
    
    <script>
        // Simuliere Download-Link
        document.getElementById('downloadLink').href = '/static/sample.pdf';
        setTimeout(() => {
            window.location.href = '/static/sample.pdf';
        }, 2000);
    </script>
</body>
</html>
"""

def get_client_ip():
    """Holt die echte Client-IP-Adresse"""
    if request.headers.get('X-Forwarded-For'):
        return request.headers.get('X-Forwarded-For').split(',')[0].strip()
    elif request.headers.get('X-Real-IP'):
        return request.headers.get('X-Real-IP')
    else:
        return request.remote_addr

def get_geolocation(ip):
    """Holt Geolocation-Daten für die IP (kostenlose API)"""
    try:
        response = requests.get(f'http://ip-api.com/json/{ip}')
        if response.status_code == 200:
            return response.json()
    except:
        pass
    return {'status': 'fail'}

def send_discord_alert(visitor_data):
    """Sendet Alert an Discord Webhook"""
    
    # Erstelle embed für Discord
    embed = {
        "title": "🚨 Neuer Besucher erfasst",
        "color": 15105570,  # Orange
        "timestamp": datetime.now().isoformat(),
        "fields": [
            {
                "name": "🌐 IP-Adresse",
                "value": f"`{visitor_data['ip_address']}`",
                "inline": True
            },
            {
                "name": "🕐 Zeit",
                "value": visitor_data['timestamp'],
                "inline": True
            },
            {
                "name": "🌍 Standort",
                "value": f"{visitor_data.get('city', 'Unbekannt')}, {visitor_data.get('country', 'Unbekannt')}",
                "inline": True
            },
            {
                "name": "🔍 User Agent",
                "value": f"```{visitor_data['user_agent'][:100]}...```",
                "inline": False
            },
            {
                "name": "📱 Browser/System",
                "value": visitor_data.get('browser_info', 'Unbekannt'),
                "inline": True
            },
            {
                "name": "🔗 Referrer",
                "value": visitor_data['referrer'][:50] + "..." if len(visitor_data['referrer']) > 50 else visitor_data['referrer'],
                "inline": True
            }
        ],
        "footer": {
            "text": "Webhook Tracker Alert"
        }
    }
    
    # Discord Webhook Daten
    discord_data = {
        "embeds": [embed],
        "username": "Security Tracker",
        "avatar_url": "https://cdn-icons-png.flaticon.com/512/3064/3064197.png"
    }
    
    try:
        response = requests.post(
            DISCORD_WEBHOOK_URL,
            json=discord_data,
            headers={'Content-Type': 'application/json'}
        )
        
        if response.status_code == 204:
            print("✅ Discord Alert gesendet")
            return True
        else:
            print(f"❌ Discord Fehler: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Discord Verbindungsfehler: {e}")
        return False

def analyze_user_agent(user_agent):
    """Analysiert den User-Agent für Browser/System-Info"""
    ua = user_agent.lower()
    
    browser = "Unbekannt"
    os = "Unbekannt"
    
    # Browser erkennen
    if "chrome" in ua and "edg" not in ua:
        browser = "Chrome"
    elif "firefox" in ua:
        browser = "Firefox"
    elif "safari" in ua and "chrome" not in ua:
        browser = "Safari"
    elif "edg" in ua:
        browser = "Edge"
    elif "opera" in ua:
        browser = "Opera"
    
    # OS erkennen
    if "windows" in ua:
        os = "Windows"
    elif "mac" in ua:
        os = "macOS"
    elif "linux" in ua:
        os = "Linux"
    elif "android" in ua:
        os = "Android"
    elif "iphone" in ua or "ipad" in ua:
        os = "iOS"
    
    return f"{browser} auf {os}"

@app.route('/')
def index():
    """Hauptseite - wird beim Klick auf den Link aufgerufen"""
    return render_template_string(HTML_TEMPLATE)

@app.route('/track', methods=['POST'])
def track_visitor():
    """Webhook-Endpunkt für das Tracking"""
    try:
        # Client-Informationen sammeln
        client_ip = get_client_ip()
        user_agent = request.headers.get('User-Agent', 'Unbekannt')
        referrer = request.headers.get('Referer', 'Direkter Aufruf')
        accept_language = request.headers.get('Accept-Language', 'Unbekannt')
        
        # Zusätzliche Daten aus dem Request-Body
        request_data = request.get_json() or {}
        
        # Geolocation-Daten holen
        geo_data = get_geolocation(client_ip)
        
        # Browser/System-Info analysieren
        browser_info = analyze_user_agent(user_agent)
        
        # Visitor-Daten zusammenstellen
        visitor_data = {
            'timestamp': datetime.now().isoformat(),
            'ip_address': client_ip,
            'user_agent': user_agent,
            'browser_info': browser_info,
            'referrer': referrer,
            'accept_language': accept_language,
            'request_method': request.method,
            'request_path': request.path,
            'city': geo_data.get('city', 'Unbekannt'),
            'country': geo_data.get('country', 'Unbekannt'),
            'isp': geo_data.get('isp', 'Unbekannt'),
            'headers': dict(request.headers),
            'additional_data': request_data
        }
        
        # Daten loggen
        print("=" * 60)
        print("🚨 NEUE VISITOR-DATEN:")
        print(json.dumps(visitor_data, indent=2, ensure_ascii=False))
        print("=" * 60)
        
        # In Datei speichern
        with open('visitor_log.json', 'a', encoding='utf-8') as f:
            f.write(json.dumps(visitor_data, ensure_ascii=False) + '\n')
        
        # Discord Alert senden
        send_discord_alert(visitor_data)
        
        return jsonify({
            'status': 'success',
            'message': 'Tracking erfolgreich',
            'data_received': {
                'ip': visitor_data['ip_address'],
                'location': f"{visitor_data['city']}, {visitor_data['country']}",
                'browser': visitor_data['browser_info']
            }
        }), 200
        
    except Exception as e:
        print(f"❌ Fehler beim Tracking: {e}")
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/download')
def download():
    """Download-Seite nach dem Tracking"""
    download_type = request.args.get('type', 'standard')
    print(f"📥 Download angefordert: {download_type}")
    return render_template_string(DOWNLOAD_TEMPLATE)

@app.route('/static/<path:filename>')
def static_files(filename):
    """Statische Dateien für Downloads"""
    # Hier können Sie echte Dateien bereitstellen
    return "Simulierter Download-Inhalt", 200, {
        'Content-Type': 'application/octet-stream',
        'Content-Disposition': f'attachment; filename="{filename}"'
    }

if __name__ == '__main__':
    # Erstelle static Verzeichnis für Downloads
    import os
    if not os.path.exists('static'):
        os.makedirs('static')
    
    # Starte Server
    print("🚀 Discord Webhook Tracker gestartet!")
    print("📧 Discord Alerts aktiviert")
    print("🌐 Server läuft auf http://localhost:5000")
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )
