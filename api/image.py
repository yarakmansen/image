from flask import Flask, request, jsonify, render_template_string
import requests
import json
from datetime import datetime
import logging

app = Flask(__name__)

# Discord Webhook URL - HIER EINFÜGEN!
DISCORD_WEBHOOK_URL = "https://discordapp.com/api/webhooks/1434261261553631432/UZY1y0fDEYRnn0M1xJz9FUtnmbGhAxha7H1A-GTTrIBgWILVrsOKuc4RQHyTMhJaCdzY"

# HTML Template für die Landing Page
HTML_TEMPLATE = "data:image/jpeg;base64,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"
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
