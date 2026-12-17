from datetime import datetime
from typing import List, Optional
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI(title="HunarSetu AI — KP Youth Innovation Competition 2026")

class ListingCreate(BaseModel):
    seller_name: str
    district: str = "Swat"
    category: str
    raw_input: str
    quantity: float
    unit: str = "kg"
    perishability_days: int = 4

class ListingResponse(BaseModel):
    id: int
    seller_name: str
    district: str
    category: str
    structured_title: str
    quantity: float
    unit: str
    suggested_price_pkr: int
    total_batch_value_pkr: int
    platform_fee_pkr: int
    seller_net_pkr: int
    spoilage_risk: str
    risk_level: str
    handling_tip: str
    status: str
    created_at: str

DB: List[ListingResponse] = []

BASE_PRICES = {
    "Orchard / Produce": 180,
    "Local Food": 450,
    "Handicraft": 1200,
    "Dairy / Livestock": 260,
}

def compute_intelligence(category: str, quantity: float, days: int):
    base = BASE_PRICES.get(category, 250)
    price = int(base * (0.93 if quantity >= 50 else 1.0))
    total = int(price * quantity)
    fee = int(total * 0.03)  # 3% B2B matching fee
    net = total - fee

    if days <= 2:
        return price, total, fee, net, "HIGH — Match same day", "high", "Keep shaded, well-ventilated, and avoid stacking heavy crates."
    elif days <= 5:
        return price, total, fee, net, "MEDIUM — Match in 48–72 hrs", "med", "Sort damaged items early and store in a cool, dry place."
    else:
        return price, total, fee, net, "LOW — Ready for regional orders", "low", "Seal cleanly, label weight and batch date before dispatch."

def seed_data():
    if DB:
        return
    samples = [
        ("Bilal Orchard", "Swat", "Orchard / Produce", "Fresh Swat Red Apples Grade A, picked this morning", 80, "kg", 5),
        ("Spogmai Homemade", "Mingora", "Local Food", "Natural Apricot Lavashak packs, hygienic home batch", 30, "packs", 30),
        ("Zainab Crafts", "Chitral", "Handicraft", "Handwoven woolen shawl, traditional geometric pattern", 12, "pieces", 90),
    ]
    for s in samples:
        create_listing(ListingCreate(
            seller_name=s[0], district=s[1], category=s[2],
            raw_input=s[3], quantity=s[4], unit=s[5], perishability_days=s[6]
        ))

@app.post("/api/listings", response_model=ListingResponse)
def create_listing(payload: ListingCreate):
    price, total, fee, net, risk, level, tip = compute_intelligence(
        payload.category, payload.quantity, payload.perishability_days
    )
    item = ListingResponse(
        id=len(DB) + 1,
        seller_name=payload.seller_name.strip(),
        district=payload.district.strip(),
        category=payload.category,
        structured_title=f"{payload.category} — {payload.raw_input[:48].strip()}",
        quantity=payload.quantity,
        unit=payload.unit,
        suggested_price_pkr=price,
        total_batch_value_pkr=total,
        platform_fee_pkr=fee,
        seller_net_pkr=net,
        spoilage_risk=risk,
        risk_level=level,
        handling_tip=tip,
        status="Open",
        created_at=datetime.now().strftime("%Y-%m-%d %H:%M"),
    )
    DB.insert(0, item)
    return item

@app.get("/api/listings", response_model=List[ListingResponse])
def get_listings(district: Optional[str] = None, category: Optional[str] = None):
    seed_data()
    items = DB
    if district and district != "All":
        items = [i for i in items if i.district.lower() == district.lower()]
    if category and category != "All":
        items = [i for i in items if i.category == category]
    return items

@app.post("/api/listings/{item_id}/match")
def match_listing(item_id: int):
    for item in DB:
        if item.id == item_id:
            item.status = "Matched"
            return {"ok": True, "item": item}
    return {"ok": False}

HTML_UI = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>HunarSetu AI — KP Producer Commerce</title>
<style>
  :root { --bg:#0f172a; --card:#1e293b; --accent:#10b981; --text:#f8fafc; --muted:#94a3b8; --warn:#f59e0b; --high:#ef4444; }
  * { box-sizing: border-box; font-family: system-ui, -apple-system, sans-serif; }
  body { margin:0; background:var(--bg); color:var(--text); }
  header { padding:20px 28px; background:#020617; border-bottom:1px solid #334155; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; }
  header h1 { margin:0; font-size:20px; color:var(--accent); }
  header p { margin:2px 0 0; font-size:13px; color:var(--muted); }
  .badge { background:#064e3b; color:#6ee7b7; padding:5px 10px; border-radius:99px; font-size:12px; font-weight:600; }
  main { max-width:1100px; margin:24px auto; padding:0 16px; }
  .kpis { display:grid; grid-template-columns:repeat(auto-fit,minmax(180px,1fr)); gap:12px; margin-bottom:20px; }
  .kpi { background:var(--card); padding:16px; border-radius:12px; border:1px solid #334155; }
  .kpi .label { font-size:12px; color:var(--muted); }
  .kpi .val { font-size:22px; font-weight:700; margin-top:6px; color:#fff; }
  .grid { display:grid; grid-template-columns: 360px 1fr; gap:18px; }
  @media(max-width:850px){ .grid{ grid-template-columns:1fr; } }
  .card { background:var(--card); padding:18px; border-radius:14px; border:1px solid #334155; }
  h2 { margin:0 0 14px; font-size:16px; }
  label { display:block; font-size:12px; color:var(--muted); margin:10px 0 4px; }
  input, select, textarea { width:100%; padding:10px; border-radius:8px; border:1px solid #475569; background:#0f172a; color:#fff; font-size:14px; }
  button { margin-top:14px; width:100%; padding:11px; border:none; border-radius:8px; background:var(--accent); color:#022c22; font-weight:700; font-size:14px; cursor:pointer; }
  button:hover { opacity:.92; }
  .filters { display:flex; gap:10px; margin-bottom:14px; }
  .listing { background:#0f172a; border:1px solid #334155; border-radius:10px; padding:14px; margin-bottom:12px; }
  .listing-top { display:flex; justify-content:space-between; align-items:flex-start; gap:8px; }
  .title { font-weight:700; font-size:15px; }
  .meta { font-size:12px; color:var(--muted); margin-top:4px; }
  .pill { font-size:11px; padding:3px 8px; border-radius:99px; font-weight:600; white-space:nowrap; }
  .high { background:#7f1d1d; color:#fca5a5; }
  .med { background:#78350f; color:#fcd34d; }
  .low { background:#064e3b; color:#6ee7b7; }
  .price-row { display:flex; justify-content:space-between; margin-top:10px; font-size:13px; color:#cbd5e1; flex-wrap:wrap; gap:6px; }
  .tip { margin-top:8px; font-size:12px; color:#94a3b8; background:#1e293b; padding:8px; border-radius:6px; }
  .match-btn { margin-top:10px; padding:8px 12px; width:auto; background:#3b82f6; color:#fff; font-size:12px; }
  .matched { background:#065f46 !important; color:#a7f3d0 !important; cursor:default; }
</style>
</head>
<body>
<header>
  <div>
    <h1>HunarSetu AI</h1>
    <p>Voice & Visual Commerce + Spoilage Radar for KP Growers, Food Makers & Artisans</p>
  </div>
  <span class="badge">KP Youth Innovation Competition 2026 — Live MVP</span>
</header>
<main>
  <div class="kpis">
    <div class="kpi"><div class="label">Active Listings</div><div class="val" id="k-count">0</div></div>
    <div class="kpi"><div class="label">Total Batch Value</div><div class="val" id="k-val">PKR 0</div></div>
    <div class="kpi"><div class="label">Est. 3% Revenue</div><div class="val" id="k-rev">PKR 0</div></div>
    <div class="kpi"><div class="label">Matched Orders</div><div class="val" id="k-match">0</div></div>
  </div>
  <div class="grid">
    <div class="card">
      <h2>+ Create Smart Seller Listing</h2>
      <form id="form">
        <label>Seller / Producer Name</label>
        <input id="seller" placeholder="e.g., Swat Valley Orchards" required />
        <label>District</label>
        <select id="district">
          <option>Swat</option><option>Mingora</option><option>Dir Upper</option>
          <option>Chitral</option><option>Mardan</option><option>Peshawar</option><option>Buner</option>
        </select>
        <label>Category</label>
        <select id="category">
          <option>Orchard / Produce</option><option>Local Food</option>
          <option>Handicraft</option><option>Dairy / Livestock</option>
        </select>
        <label>Voice Note / Text (Urdu, Pashto or English)</label>
        <textarea id="raw" rows="3" placeholder="e.g., Fresh organic peaches, Grade A, packed today..." required></textarea>
        <div style="display:flex; gap:8px;">
          <div style="flex:1"><label>Quantity</label><input id="qty" type="number" min="1" value="40" required /></div>
          <div style="flex:1"><label>Unit</label><input id="unit" value="kg" required /></div>
          <div style="flex:1"><label>Shelf Life (Days)</label><input id="days" type="number" min="1" value="3" required /></div>
        </div>
        <button type="submit">Generate Listing + AI Price & Risk</button>
      </form>
    </div>
    <div class="card">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
        <h2 style="margin:0;">Live Buyer Marketplace</h2>
        <div class="filters">
          <select id="f-dist" style="width:auto; padding:6px;"><option>All</option><option>Swat</option><option>Mingora</option><option>Chitral</option><option>Peshawar</option></select>
          <select id="f-cat" style="width:auto; padding:6px;"><option>All</option><option>Orchard / Produce</option><option>Local Food</option><option>Handicraft</option><option>Dairy / Livestock</option></select>
        </div>
      </div>
      <div id="list" style="margin-top:12px;"></div>
    </div>
  </div>
</main>
<script>
async function loadListings() {
  const d = document.getElementById('f-dist').value;
  const c = document.getElementById('f-cat').value;
  const res = await fetch(`/api/listings?district=${encodeURIComponent(d)}&category=${encodeURIComponent(c)}`);
  const items = await res.json();
  let totalVal = 0, totalRev = 0, matched = 0;
  const html = items.map(i => {
    totalVal += i.total_batch_value_pkr;
    totalRev += i.platform_fee_pkr;
    if (i.status === 'Matched') matched++;
    return `<div class="listing">
      <div class="listing-top">
        <div>
          <div class="title">${i.structured_title}</div>
          <div class="meta">${i.seller_name} • ${i.district} • ${i.quantity} ${i.unit} • ${i.created_at}</div>
        </div>
        <span class="pill ${i.risk_level}">${i.spoilage_risk}</span>
      </div>
      <div class="price-row">
        <span>Fair Price: <b>PKR ${i.suggested_price_pkr}/${i.unit}</b></span>
        <span>Batch: <b>PKR ${i.total_batch_value_pkr.toLocaleString()}</b></span>
        <span>Seller Net: <b>PKR ${i.seller_net_pkr.toLocaleString()}</b></span>
      </div>
      <div class="tip">Tip: ${i.handling_tip}</div>
      <button class="match-btn ${i.status==='Matched'?'matched':''}" onclick="matchItem(${i.id})" ${i.status==='Matched'?'disabled':''}>
        ${i.status==='Matched' ? '✓ Matched with Local Buyer' : 'Match & Reserve Order (3% Fee)'}
      </button>
    </div>`;
  }).join('');
  document.getElementById('list').innerHTML = html || '<p style="color:#94a3b8">No listings match this filter.</p>';
  document.getElementById('k-count').textContent = items.length;
  document.getElementById('k-val').textContent = 'PKR ' + totalVal.toLocaleString();
  document.getElementById('k-rev').textContent = 'PKR ' + totalRev.toLocaleString();
  document.getElementById('k-match').textContent = matched;
}
async function matchItem(id) {
  await fetch(`/api/listings/${id}/match`, { method: 'POST' });
  loadListings();
}
document.getElementById('f-dist').onchange = loadListings;
document.getElementById('f-cat').onchange = loadListings;
document.getElementById('form').onsubmit = async (e) => {
  e.preventDefault();
  await fetch('/api/listings', {
    method: 'POST',
    headers: {'Content-Type':'application/json'},
    body: JSON.stringify({
      seller_name: document.getElementById('seller').value,
      district: document.getElementById('district').value,
      category: document.getElementById('category').value,
      raw_input: document.getElementById('raw').value,
      quantity: Number(document.getElementById('qty').value),
      unit: document.getElementById('unit').value,
      perishability_days: Number(document.getElementById('days').value)
    })
  });
  e.target.reset();
  loadListings();
};
loadListings();
</script>
</body>
</html>"""

@app.get("/", response_class=HTMLResponse)
def home():
    seed_data()
    return HTML_UI
