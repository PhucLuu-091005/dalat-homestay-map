import json, sys

RAW = "data/raw/"
dests = json.load(open(RAW + "destinations.json"))
g1 = json.load(open(RAW + "geocode.json"))
g2 = json.load(open(RAW + "geocode2.json"))

# Hand-checked picks where the street query hit a business or the wrong ward.
OVERRIDES = {
    "VP Lữ Gia": (11.95025, 108.46386, "6 Đ. Lữ Gia, Lâm Viên - Đà Lạt"),
    "VP Phan Bội Châu": (11.94457, 108.43756, "53-55 Phan Bội Châu, Xuân Hương - Đà Lạt"),
    "Cam Ly (Đầu Đường) - 30K": (11.941805, 108.420848, "Đầu đường Cam Ly (gần thác Cam Ly)"),
    "Cam Ly (Cuối đường)": (11.96108, 108.39516, "Cuối đường Cam Ly"),
    "Cô Bắc": (11.94779, 108.45879, None),
    "An Tôn": (11.93838, 108.41438, None),
    "Cổ Loa": (11.95433, 108.43495, None),
    "Cù Chính Lan": (11.978, 108.45315, None),
    "Đinh Công Tráng": (11.96629, 108.42748, None),
    "Công Chúa Ngọc Hân": (11.97497, 108.43057, None),
    "Đống Đa": (11.9243, 108.44583, None),
    "Đào Duy Từ": (11.9332, 108.43299, None),
    "Gio An": (11.937747, 108.420112, "Đường Gio An, Cam Ly - Đà Lạt"),
    "Hàn Thuyên": (11.94567, 108.42449, None),
    "Hoàng Diệu": (11.94234, 108.42614, None),
    "Huỳnh Thúc Kháng": (11.9355, 108.42913, None),
    "Kim Đồng": (11.95355, 108.42451, None),
    "Hải Thượng": (11.94272, 108.43109, None),
    "Lê Hồng Phong": (11.93327, 108.42941, None),
    "Lê Thị Hồng Gấm": (11.94199, 108.438, None),
    "La Sơn Phu Tử": (11.95443, 108.43044, None),
    "Lê Văn Tám": (11.93815, 108.45566, None),
    "Khởi Nghĩa Bắc Sơn": (11.93633, 108.44953, None),
    "Lê Quý Đôn": (11.94125, 108.43102, None),
    "Lê Thánh Tôn": (11.94664, 108.42764, None),
    "Lữ Gia": (11.953393, 108.46037, None),
    "Lý Nam Đế": (11.96084, 108.43959, None),
    "Lý Tự Trọng": (11.94597, 108.43854, None),
    "Mai Anh Đào": (11.97717, 108.44662, None),
    "Lê Lai": (11.94527, 108.4221, None),
    "Cao Bá Quát": (11.969222, 108.430757, "Đường Cao Bá Quát, Lang Biang - Đà Lạt"),
    "Mimoza (Cuối đường) - Chặng dài 50K": (11.905583, 108.462355, "Đèo Mimosa (ước lượng cuối đường)"),
    "Lý Thường Kiệt": (11.958202, 108.467004, None),
    "Chu Văn An (ĐƯỜNG CẤM TẢI)": (11.937265, 108.442414, None),
    "Dã Tượng": (11.94598, 108.425394, None),
    "Đồi Thông Tin": (11.9683, 108.43963, None),
}
UNRESOLVED = {"723 - 20K", "Cao Thắng", "Cách Mạng Tháng 8", "An Dương Vương", "An Bình",
              "Hòn Bồ", "Khu Đồi Trà", "Châu Văn Liêm", "H T C Chúa"}

out, seen = [], set()
for d in dests:
    name = d["name"]
    key = (name, d["col10"])
    if key in seen:
        continue
    seen.add(key)
    lat = lng = None
    addr = d["addr"]
    if name in OVERRIDES:
        lat, lng, a = OVERRIDES[name]
        addr = a or addr
    elif name not in UNRESOLVED:
        hit = g1.get(d["addr"]) or g1.get(d["addr"].replace("Đường 3/4", "Đường 3 Tháng 4"))
        if hit:
            lat, lng = hit[0]["lat"], hit[0]["lng"]
    is_office = name.startswith("VP ")
    out.append({
        "name": name,
        "addr": addr,
        "lat": round(lat, 6) if lat else None,
        "lng": round(lng, 6) if lng else None,
        "office": is_office,
        "depart": d["depart"][:5],
        "arrive": d["arrive"],
        "eta": d["col10"],
        "note": d["note"],
        "price": d["price"] or "500K",
    })
missing = [o["name"] for o in out if o["lat"] is None]
print(len(out), "destinations;", len(missing), "unresolved:", missing, file=sys.stderr)
json.dump(out, open("data/destinations.json", "w"), ensure_ascii=False, indent=1)
