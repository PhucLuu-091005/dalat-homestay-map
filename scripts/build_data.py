import json
import os
import re
import unicodedata

RAW = "data/raw/"


def load(path, default):
    return json.load(open(path)) if os.path.exists(path) else default


def slug(s):
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").replace("đ", "d").replace("Đ", "D")
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:40]


listings = load(RAW + "homestays_maps.json", [])
details = {d["ftid"]: d for d in load(RAW + "details2.json", []) if d["found"]}
shortlist_details = [d for d in load(RAW + "details.json", []) if d["found"]]
social = {s["name"]: s for s in load(RAW + "social.json", [])}
verdicts = load("data/verdicts.json", {})

SHEET_NOTES = {
    "Feb House": {"price": "490k/đêm phòng Dawn (Threads, 29/11/2026)", "note": "Sheet: home dễ tìm, gần trung tâm, phòng sạch thơm, cách chợ Đà Lạt 1km.", "checkin": "14:00 - 22:00", "checkout": "trước 12:00"},
    "THE ARIX House & Studio": {"price": "390 - 750k tùy phòng (web: Standard 450k, Deluxe 520k, Signature 750k)", "note": "Sheet: cách chợ Đà Lạt 1.8km, view đẹp. Tự check-in bằng mã khóa, ra vào 24/7.", "checkin": "14:00 - 22:30", "checkout": "7:00 - 12:00"},
    "Ấm Homestay": {"price": "Phòng 2 khách 300 - 500k; phòng 4 khách 600 - 700k (sheet)", "note": "Tên trong sheet: Cái nhà ấm.", "checkin": "sau 14:00", "checkout": "trước 12:00"},
    "Little Chái Nho Đà Lạt": {"price": "380 - 530k (Ohdidi, đêm 2-3/12); sheet ghi 300 - 350k/2 người", "note": "", "checkin": "13:00 - 14:00", "checkout": "12:00"},
    "Trốn Home in Dalat": {"price": "3xx - 8xx/đêm; phòng Thở khuyến mãi 550k", "note": "Ở Lang Biang, xa trung tâm. Quản gia 24/7.", "checkin": "14:00", "checkout": "12:00"},
}
SOCIAL_ALIAS = {"Ấm Homestay": "Cái Nhà Ấm / Ấm Homestay", "Little Chái Nho Đà Lạt": "Little Chái Nho"}


ROOM_SUFFIX = re.compile(r" - (Double|Deluxe|Standard|Superior|Triple|Family|Comfort|Quadruple|8-Bed|One-Bedroom|Two-Bedroom|Three-Bedroom|Executive|King|Bungalow|Apartment|Attic|Villa 1|Guest|Private|home\\b).*$")


def display_name(name):
    return ROOM_SUFFIX.sub("", name.replace("\\n", " ")).strip()


def review_file(place_name):
    path = RAW + "reviews/" + slug(place_name) + ".json"
    return load(path, None)


places = {}


def add_place(d, shortlist=False):
    key = d["ftid2"]
    if key in places:
        places[key]["shortlist"] |= shortlist
        return places[key]
    rv = review_file(d["name"]) or {}
    places[key] = {
        "id": slug(d["name"]),
        "name": d["name"],
        "lat": round(d["lat"], 6),
        "lng": round(d["lng"], 6),
        "addr": d.get("addr") or "",
        "rating": d.get("rating"),
        "reviews": d.get("reviews"),
        "checkin": d.get("checkin"),
        "checkout": d.get("checkout"),
        "phone": d.get("phone"),
        "web": d.get("web"),
        "prices": [],
        "listingNames": [],
        "shortlist": shortlist,
        "scanned": rv.get("scanned"),
        "reviewHits": rv.get("matches", []),
    }
    return places[key]


for d in shortlist_details:
    add_place(d, shortlist=True)

orphans = []
for x in listings:
    d = details.get(x["ftid"])
    if d:
        p = add_place(d)
        if x["price_k"]:
            p["prices"].append(x["price_k"])
        p["listingNames"].append(x["name"])
    else:
        orphans.append(x)

for x in orphans:
    key = "L" + slug(display_name(x["name"]))
    if key in places:
        if x["price_k"]:
            places[key]["prices"].append(x["price_k"])
        places[key]["listingNames"].append(x["name"])
        continue
    places[key] = {
        "id": key[1:] + "-l",
        "name": display_name(x["name"]),
        "lat": round(x["lat"], 6),
        "lng": round(x["lng"], 6),
        "addr": "",
        "rating": None,
        "reviews": None,
        "checkin": None,
        "checkout": None,
        "phone": None,
        "web": None,
        "prices": [x["price_k"]] if x["price_k"] else [],
        "listingNames": [x["name"]],
        "shortlist": False,
        "listingOnly": True,
        "scanned": None,
        "reviewHits": [],
    }

out = []
for p in places.values():
    sheet = SHEET_NOTES.get(p["name"])
    soc = social.get(SOCIAL_ALIAS.get(p["name"], p["name"]))
    v = verdicts.get(p["id"], {})
    prices = sorted(set(q for q in p.pop("prices") if q and q >= 100))
    p["priceGoogle"] = [prices[0], prices[-1]] if prices else None
    p["sheet"] = sheet
    p["social"] = soc
    p["luggage"] = v.get("luggage", "unknown")
    p["early"] = v.get("early", "unknown")
    p["verdictNote"] = v.get("note", "")
    hits = p.pop("reviewHits")
    picked = [hits[i] for i in v["quotes"] if i < len(hits)] if "quotes" in v else hits[:3]
    p["reviewHitCount"] = len(hits)
    # Public page: keep only the quoted text, drop reviewer names and owner replies.
    p["reviewHits"] = [{"text": h["text"][:400]} for h in picked]
    p["mapsUrl"] = "https://www.google.com/maps/search/" + (p["name"] + " " + p["addr"]).strip().replace(" ", "+")
    out.append(p)

out.sort(key=lambda p: (not p["shortlist"], p["name"]))
dests = json.load(open("data/destinations.json"))
payload = {"generated": "2026-12-01", "priceDate": "1/3/2027, 2 khách, 1 đêm", "destinations": dests, "homestays": out}
with open("web/data.js", "w") as f:
    f.write("window.DATA = ")
    json.dump(payload, f, ensure_ascii=False)
    f.write(";\n")
print(len(out), "homestays,", sum(1 for p in out if p.get("listingOnly")), "listing-only,", sum(1 for p in out if p["reviewHits"]), "with review hits")
