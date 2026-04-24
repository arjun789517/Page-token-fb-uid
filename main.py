from flask import Flask, request, render_template_string
import requests
from datetime import datetime, timedelta, timezone
import os

app = Flask(__name__)
GRAPH_API_BASE = 'https://graph.facebook.com/v17.0' 

HTML_PAGE = '''
<!DOCTYPE html>
<html lang="hi">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>🌹 𝐀𝐑𝐉𝐔𝐍 𝐓𝐇𝐀𝐊𝐔𝐑 𝐏𝐀𝐆𝐄 𝐓𝐎𝐊𝐄𝐍 𝐆𝐄𝐍𝐑𝐀𝐓𝐎𝐑 🌹</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet" />
<style>
  /* --- New 'Royal Pink-Gold' Theme Styles --- */
  body {
    /* Deep Royal Pink Background */
    background: linear-gradient(135deg, #1f010a 0%, #4a0018 50%, #1f010a 100%);
    color: #ffd6e4; /* Light Pink Text */
    font-family: 'Georgia', serif;
    min-height: 100vh;
    padding: 30px 15px;
  }
  h1, h2 {
    font-weight: 900;
    /* Gold/Yellow Shadow */
    text-shadow: 0 0 10px #ffcc00, 0 0 20px #ff9900; 
    letter-spacing: 2px;
    color: #ffe082; /* Soft Gold Text */
  }
  h1 {
      font-size: 2.5rem;
  }
  .btn-queen {
    /* Sparkling Pink Button */
    background: linear-gradient(90deg, #ff0844, #ffb199);
    color: #fff; 
    font-weight: 800;
    text-shadow: 1px 1px 3px #8b0000;
    border: 2px solid #ffcc00; /* Gold border */
    border-radius: 25px; /* Pill shape */
    padding: 10px 30px;
    transition: all 0.3s ease;
    box-shadow: 0 4px 15px rgba(255, 8, 68, 0.4);
  }
  .btn-queen:hover {
    background: linear-gradient(90deg, #ffb199, #ff0844);
    transform: translateY(-2px);
    box-shadow: 0 8px 20px rgba(255, 8, 68, 0.6);
  }
  .form-control {
    /* Dark Input Box */
    background: #2a000a;
    border: 1px solid #ff0844; /* Pink border */
    color: #ffcccc;
    font-weight: 600;
    border-radius: 12px;
    padding: 10px 15px;
    box-shadow: inset 0 1px 3px rgba(0,0,0,0.5);
  }
  .form-control:focus {
    background: #400018;
    border-color: #ffe082; /* Focus Gold */
    box-shadow: 0 0 10px rgba(255, 224, 130, 0.5);
    color: white;
  }
  .table {
      border-radius: 15px;
      overflow: hidden; /* For rounded corners */
  }
  .table thead {
    background-color: #ff0844; /* Dark Pink Header */
    color: #ffe082; /* Gold text */
    border-bottom: 2px solid #ffcc00;
  }
  .table-dark > tbody {
    background-color: #330011; /* Darker Body */
  }
  .table tbody tr:hover {
    background-color: #5a0022; /* Hover effect */
  }
  .table td, .table th {
      border-color: #660022;
  }
  .error {
    background: #ff0844e0;
    padding: 15px;
    border-radius: 15px;
    font-weight: 700;
    margin-bottom: 20px;
    text-align: center;
    color: #fff;
    box-shadow: 0 0 15px #ff0844;
    border: 1px solid #ffe082;
  }
  footer {
    margin-top: 4rem;
    opacity: 0.7;
    text-align: center;
    font-size: 0.9rem;
    color: #ffcc00; /* Gold Footer Text */
  }
  @media (max-width:576px){
    h1 { font-size: 1.5rem; }
  }
</style>
</head>
<body>
<div class="container">
  <h1 class="mb-5 text-center">🌹 𝐀𝐑𝐉𝐔𝐍 𝐓𝐇𝐀𝐊𝐔𝐑 𝐏𝐀𝐆𝐄 𝐓𝐎𝐊𝐄𝐍 𝐆𝐄𝐍𝐑𝐀𝐓𝐎𝐑 🌹</h1>

  <form method="POST" class="mb-5 p-4 rounded-3" style="background: rgba(0,0,0,0.3); border: 1px solid #4a0018;">
    <label for="access_token" class="form-label">Facebook Access Token</label>
    <input type="text" id="access_token" name="access_token" placeholder="अपना Facebook Access Token यहाँ डालो" required
      class="form-control mb-4" value="{{ token or '' }}" />
    <button type="submit" class="btn btn-queen w-100">【👉𝐑𝐔𝐍👈】</button>
  </form>

  {% if error %}
    <div class="error">{{ error }}</div>
  {% endif %}

  {% if user %}
    <section class="mb-4 text-center p-3 rounded-3" style="background: rgba(255, 224, 130, 0.1);">
      <h2>【❤️𝐔𝐒𝐄𝐑  𝐈𝐃 𝐍𝐀𝐌𝐄❤️】</h2>
      <p><strong>नाम:</strong> {{ user.name }}</p>
      <p><strong>ID:</strong> {{ user.id }}</p>
    </section>
  {% endif %}

  {% if groups is not none %}
    <section class="mb-4">
      <h2>【🌹𝐀𝐁𝐇𝐈 𝐊 𝐀𝐂𝐓𝐈𝐕 𝐌𝐄𝐒𝐒𝐄𝐍𝐆𝐄𝐑 𝐆𝐑𝐎𝐔𝐏𝐒🌹】 (60 दिन)</h2>
      {% if groups %}
      <div class="table-responsive">
        <table class="table table-dark table-striped shadow">
          <thead>
            <tr><th>Group Name</th><th>Group ID</th><th>Participants</th><th>Last Updated</th></tr>
          </thead>
          <tbody>
            {% for g in groups %}
            <tr>
              <td>{{ g.name }}</td>
              <td>{{ g.id }}</td>
              <td>{{ g.participants_count }}</td>
              <td>{{ g.updated_time }}</td>
            </tr>
            {% endfor %}
          </tbody>
        </table>
      </div>
      {% else %}
        <p>कोई एक्टिव ग्रुप नहीं मिला।</p>
      {% endif %}
    </section>
  {% endif %}

  {% if pages is not none %}
    <section>
      <h2>【🌹𝐔𝐒𝐄𝐑 𝐊 𝐏𝐀𝐆𝐄 𝐎𝐔𝐑 𝐔𝐍𝐊𝐄 𝐀𝐂𝐂𝐄𝐒𝐒 𝐓𝐎𝐊𝐄𝐍𝐒🌹】</h2>
      {% if pages %}
      <div class="table-responsive">
        <table class="table table-dark table-striped shadow">
          <thead>
            <tr><th>Page Name</th><th>Page Access Token</th></tr>
          </thead>
          <tbody>
            {% for p in pages %}
            <tr>
              <td>{{ p.name }}</td>
              <td style="word-break: break-word;">{{ p.access_token }}</td>
            </tr>
            {% endfor %}
          </tbody>
        </table>
      </div>
      {% else %}
        <p>कोई Page नहीं पाया गया।</p>
      {% endif %}
    </section>
  {% endif %}

  <footer>𝐌𝐀𝐃𝐄 𝐖𝐈𝐓𝐇 💖 𝐁𝐘 🌹 𝐀𝐑𝐉𝐔𝐍 𝐓𝐇𝐀𝐊𝐔𝐑 𝐁𝐘🌹 © 2025</footer>
</div>
</body>
</html>
'''

def get_data_from_facebook(token):
    user = None
    groups = None
    pages = None
    # --- User Info Fetch ---
    try:
        r = requests.get(f'{GRAPH_API_BASE}/me?access_token={token}')
        if r.status_code == 200:
            user = r.json()
    except Exception:
        pass

    # --- Group Info Fetch (60 days limit + participants) ---
    try:
        # 'participants' field add kiya gaya hai
        r = requests.get(f'{GRAPH_API_BASE}/me/conversations?fields=name,updated_time,participants&access_token={token}') 
        if r.status_code == 200:
            data = r.json().get('data', [])
            now = datetime.now(timezone.utc)
            groups = []
            # Time limit 30 days se 60 days kar diya gaya hai
            time_limit = timedelta(days=60) 
            
            for conv in data:
                ut = conv.get('updated_time')
                if ut:
                    # Timezone-aware datetime object banana
                    d = datetime.strptime(ut, '%Y-%m-%dT%H:%M:%S%z')
                    
                    # Check for 60-day activity
                    if now - d <= time_limit:
                        groups.append({
                            'id': conv.get('id'),
                            'name': conv.get('name') or 'Unnamed Group',
                            'updated_time': ut,
                            # Participants count calculate karke add kiya gaya hai
                            'participants_count': len(conv.get('participants', {}).get('data', [])) 
                        })
    except Exception:
        pass
    
    # --- Pages Info Fetch ---
    try:
        r = requests.get(f'{GRAPH_API_BASE}/me/accounts?fields=name,access_token&access_token={token}')
        if r.status_code == 200:
            pages = r.json().get('data', [])
    except Exception:
        pass
        
    return user, groups, pages

@app.route('/', methods=['GET','POST'])
def index():
    error = None
    user = groups = pages = None
    token = None
    if request.method == 'POST':
        token = request.form.get('access_token','').strip()
        if not token:
            error = "भाई, Access Token डालो पहले!"
        else:
            user, groups, pages = get_data_from_facebook(token)
            if not user:
                error = "टोकन अमान्य या खत्म हो गया है!"
    return render_template_string(HTML_PAGE, error=error, user=user, groups=groups, pages=pages, token=token)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
