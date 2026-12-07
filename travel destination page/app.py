"""
Travel Destination Page - a single-file Flask project.

Run:
    pip install flask
    python app.py
Then open http://127.0.0.1:5000
"""

from flask import Flask, abort, jsonify, render_template_string, request

app = Flask(__name__)

# ---------------------------------------------------------------------------
# Data (replace or extend with a database later)
# ---------------------------------------------------------------------------
DESTINATIONS = [
    {
        "id": 1, "name": "Goa", "country": "India", "category": "Beach",
        "emoji": "🏖️", "color": "#f7b733", "best_time": "Nov - Feb",
        "budget": "₹₹", "rating": 4.6,
        "description": "Golden beaches, Portuguese-era churches, seafood shacks and lively nightlife.",
        "highlights": ["Baga Beach", "Basilica of Bom Jesus", "Fort Aguada", "Dudhsagar Falls"],
    },
    {
        "id": 2, "name": "Manali", "country": "India", "category": "Mountain",
        "emoji": "🏔️", "color": "#4facfe", "best_time": "Mar - Jun, Dec - Jan",
        "budget": "₹₹", "rating": 4.5,
        "description": "A Himalayan valley town known for snow, trekking, paragliding and Rohtang Pass.",
        "highlights": ["Solang Valley", "Rohtang Pass", "Hadimba Temple", "Old Manali"],
    },
    {
        "id": 3, "name": "Jaipur", "country": "India", "category": "Heritage",
        "emoji": "🏯", "color": "#f093fb", "best_time": "Oct - Mar",
        "budget": "₹₹", "rating": 4.5,
        "description": "The Pink City: grand forts, palaces, bazaars and rich Rajasthani food.",
        "highlights": ["Amber Fort", "City Palace", "Hawa Mahal", "Jantar Mantar"],
    },
    {
        "id": 4, "name": "Kerala Backwaters", "country": "India", "category": "Nature",
        "emoji": "🛶", "color": "#43e97b", "best_time": "Sep - Mar",
        "budget": "₹₹₹", "rating": 4.7,
        "description": "Peaceful houseboat cruises through palm-lined canals, with spice hills nearby.",
        "highlights": ["Alleppey Houseboat", "Munnar Tea Gardens", "Kumarakom", "Periyar Wildlife"],
    },
    {
        "id": 5, "name": "Paris", "country": "France", "category": "City",
        "emoji": "🗼", "color": "#fa709a", "best_time": "Apr - Jun, Sep - Oct",
        "budget": "₹₹₹₹", "rating": 4.7,
        "description": "Art, cafés, fashion and iconic landmarks along the Seine.",
        "highlights": ["Eiffel Tower", "Louvre Museum", "Montmartre", "Seine River Cruise"],
    },
    {
        "id": 6, "name": "Bali", "country": "Indonesia", "category": "Beach",
        "emoji": "🌴", "color": "#30cfd0", "best_time": "Apr - Oct",
        "budget": "₹₹₹", "rating": 4.6,
        "description": "Rice terraces, temples, surf beaches and a relaxed island vibe.",
        "highlights": ["Ubud", "Uluwatu Temple", "Tegallalang Rice Terraces", "Nusa Penida"],
    },
    {
        "id": 7, "name": "Kyoto", "country": "Japan", "category": "Heritage",
        "emoji": "⛩️", "color": "#ff9a9e", "best_time": "Mar - May, Oct - Nov",
        "budget": "₹₹₹₹", "rating": 4.8,
        "description": "Traditional temples, tea houses, geisha districts and stunning seasonal colors.",
        "highlights": ["Fushimi Inari Shrine", "Kinkaku-ji", "Arashiyama Bamboo Grove", "Gion"],
    },
    {
        "id": 8, "name": "Swiss Alps", "country": "Switzerland", "category": "Mountain",
        "emoji": "🚠", "color": "#a1c4fd", "best_time": "Dec - Mar, Jun - Sep",
        "budget": "₹₹₹₹", "rating": 4.9,
        "description": "Scenic trains, alpine lakes, ski resorts and charming mountain villages.",
        "highlights": ["Zermatt & Matterhorn", "Jungfraujoch", "Interlaken", "Lucerne"],
    },
]

CATEGORIES = sorted({d["category"] for d in DESTINATIONS})

# ---------------------------------------------------------------------------
# Templates
# ---------------------------------------------------------------------------
BASE_CSS = """
<style>
  :root { --bg:#0f172a; --card:#1e293b; --text:#e2e8f0; --muted:#94a3b8; --accent:#38bdf8; }
  * { box-sizing:border-box; margin:0; padding:0; }
  body { font-family:'Segoe UI',system-ui,sans-serif; background:var(--bg); color:var(--text); line-height:1.6; }
  a { color:inherit; text-decoration:none; }
  header { padding:14px 6%; display:flex; justify-content:space-between; align-items:center;
           background:#0b1220; position:sticky; top:0; z-index:10; }
  header .logo { font-weight:700; font-size:1.2rem; color:var(--accent); }
  header nav a { margin-left:20px; color:var(--muted); }
  header nav a:hover { color:var(--text); }
  .hero { text-align:center; padding:70px 6% 40px;
          background:linear-gradient(135deg,#0ea5e9 0%,#6366f1 100%); }
  .hero h1 { font-size:2.6rem; margin-bottom:10px; }
  .hero p { opacity:.9; margin-bottom:26px; }
  .filters { display:flex; flex-wrap:wrap; gap:10px; justify-content:center; }
  .filters input, .filters select, .filters button {
      padding:11px 16px; border-radius:10px; border:none; font-size:1rem; }
  .filters input { min-width:260px; }
  .filters button { background:#0f172a; color:#fff; cursor:pointer; }
  .filters button:hover { background:#020617; }
  main { padding:40px 6%; }
  .grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(260px,1fr)); gap:24px; }
  .card { background:var(--card); border-radius:16px; overflow:hidden;
          transition:transform .2s, box-shadow .2s; }
  .card:hover { transform:translateY(-6px); box-shadow:0 12px 30px rgba(0,0,0,.4); }
  .card .banner { height:140px; display:flex; align-items:center; justify-content:center; font-size:4rem; }
  .card .body { padding:18px; }
  .card h3 { margin-bottom:2px; }
  .muted { color:var(--muted); font-size:.9rem; }
  .tag { display:inline-block; background:#334155; padding:2px 10px; border-radius:999px;
         font-size:.78rem; margin-top:8px; }
  .meta { display:flex; justify-content:space-between; margin-top:12px; font-size:.9rem; }
  .empty { text-align:center; color:var(--muted); padding:60px 0; }
  .detail { max-width:820px; margin:0 auto; }
  .detail .banner { height:220px; border-radius:18px; display:flex; align-items:center;
                    justify-content:center; font-size:6rem; margin-bottom:24px; }
  .detail h1 { font-size:2.2rem; }
  .facts { display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); gap:14px; margin:22px 0; }
  .fact { background:var(--card); padding:14px; border-radius:12px; }
  .fact span { display:block; color:var(--muted); font-size:.8rem; }
  .detail ul { margin:10px 0 24px 22px; }
  .btn { display:inline-block; background:var(--accent); color:#0f172a; padding:10px 22px;
         border-radius:10px; font-weight:600; }
  footer { text-align:center; padding:28px; color:var(--muted); font-size:.9rem; }
</style>
"""

HOME_HTML = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Wanderly - Travel Destinations</title>
  """ + BASE_CSS + """
</head>
<body>
  <header>
    <a class="logo" href="/">✈️ Wanderly</a>
    <nav><a href="/">Destinations</a><a href="/about">About</a></nav>
  </header>

  <section class="hero">
    <h1>Find your next adventure</h1>
    <p>Explore handpicked destinations around the world.</p>
    <form class="filters" method="get" action="/">
      <input type="text" name="q" placeholder="Search destination or country..." value="{{ q }}">
      <select name="category">
        <option value="">All categories</option>
        {% for c in categories %}
          <option value="{{ c }}" {% if c == selected %}selected{% endif %}>{{ c }}</option>
        {% endfor %}
      </select>
      <select name="sort">
        <option value="rating" {% if sort == 'rating' %}selected{% endif %}>Top rated</option>
        <option value="name" {% if sort == 'name' %}selected{% endif %}>Name (A-Z)</option>
      </select>
      <button type="submit">Search</button>
    </form>
  </section>

  <main>
    {% if destinations %}
      <div class="grid">
        {% for d in destinations %}
          <a class="card" href="/destination/{{ d.id }}">
            <div class="banner" style="background:linear-gradient(135deg,{{ d.color }},#1e293b)">{{ d.emoji }}</div>
            <div class="body">
              <h3>{{ d.name }}</h3>
              <div class="muted">{{ d.country }}</div>
              <span class="tag">{{ d.category }}</span>
              <div class="meta"><span>⭐ {{ d.rating }}</span><span>{{ d.budget }}</span></div>
            </div>
          </a>
        {% endfor %}
      </div>
    {% else %}
      <div class="empty">No destinations match your search. Try something else.</div>
    {% endif %}
  </main>

  <footer>© 2026 Wanderly · Travel Destination Page</footer>
</body>
</html>
"""

DETAIL_HTML = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{{ d.name }} - Wanderly</title>
  """ + BASE_CSS + """
</head>
<body>
  <header>
    <a class="logo" href="/">✈️ Wanderly</a>
    <nav><a href="/">Destinations</a><a href="/about">About</a></nav>
  </header>

  <main>
    <div class="detail">
      <div class="banner" style="background:linear-gradient(135deg,{{ d.color }},#1e293b)">{{ d.emoji }}</div>
      <h1>{{ d.name }}, <span class="muted" style="font-size:1.4rem">{{ d.country }}</span></h1>
      <span class="tag">{{ d.category }}</span>
      <p style="margin-top:14px">{{ d.description }}</p>

      <div class="facts">
        <div class="fact"><span>Rating</span>⭐ {{ d.rating }} / 5</div>
        <div class="fact"><span>Best time</span>{{ d.best_time }}</div>
        <div class="fact"><span>Budget</span>{{ d.budget }}</div>
      </div>

      <h3>Top highlights</h3>
      <ul>{% for h in d.highlights %}<li>{{ h }}</li>{% endfor %}</ul>

      <a class="btn" href="/">← Back to destinations</a>
    </div>
  </main>

  <footer>© 2026 Wanderly · Travel Destination Page</footer>
</body>
</html>
"""

ABOUT_HTML = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
  <title>About - Wanderly</title>
  """ + BASE_CSS + """
</head>
<body>
  <header>
    <a class="logo" href="/">✈️ Wanderly</a>
    <nav><a href="/">Destinations</a><a href="/about">About</a></nav>
  </header>
  <main>
    <div class="detail">
      <h1>About this project</h1>
      <p style="margin:14px 0">A simple travel destination page built with Python and Flask.
      Browse, search and filter destinations, and open a detail page for each one.</p>
      <a class="btn" href="/">Explore destinations</a>
    </div>
  </main>
  <footer>© 2026 Wanderly · Travel Destination Page</footer>
</body>
</html>
"""

# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
def filter_destinations(q="", category="", sort="rating"):
    results = DESTINATIONS
    if q:
        ql = q.lower()
        results = [d for d in results
                   if ql in d["name"].lower() or ql in d["country"].lower()
                   or ql in d["category"].lower()]
    if category:
        results = [d for d in results if d["category"] == category]
    if sort == "name":
        return sorted(results, key=lambda d: d["name"])
    return sorted(results, key=lambda d: d["rating"], reverse=True)


@app.route("/")
def home():
    q = request.args.get("q", "").strip()
    category = request.args.get("category", "")
    sort = request.args.get("sort", "rating")
    return render_template_string(
        HOME_HTML,
        destinations=filter_destinations(q, category, sort),
        categories=CATEGORIES, q=q, selected=category, sort=sort,
    )


@app.route("/destination/<int:dest_id>")
def destination(dest_id):
    d = next((x for x in DESTINATIONS if x["id"] == dest_id), None)
    if d is None:
        abort(404)
    return render_template_string(DETAIL_HTML, d=d)


@app.route("/about")
def about():
    return render_template_string(ABOUT_HTML)


@app.route("/api/destinations")
def api_destinations():
    """JSON API: /api/destinations?q=goa&category=Beach"""
    return jsonify(filter_destinations(
        request.args.get("q", "").strip(),
        request.args.get("category", ""),
        request.args.get("sort", "rating"),
    ))


@app.errorhandler(404)
def not_found(_):
    return "<h2 style='font-family:sans-serif;text-align:center;margin-top:80px'>404 - Page not found. <a href='/'>Go home</a></h2>", 404


if __name__ == "__main__":
    app.run(debug=True)