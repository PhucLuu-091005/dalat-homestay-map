# Xe Thành Bưởi → Homestay Đà Lạt

Static map: pick a Thành Bưởi drop-off point in Đà Lạt and see nearby homestays sorted by distance, with price, check-in/out times and whether early luggage drop / early check-in is possible.

- `web/` is the site (GitHub Pages deploys this folder).
- `scripts/build_destinations.py` and `scripts/build_data.py` rebuild `web/data.js` from `data/raw/` (not committed: raw sheet export and scraped reviews).
- `data/verdicts.json` holds the luggage / early check-in labels summarised from Google Maps reviews and social posts.

Distances are straight-line. Google prices are for 1/3/2027, 2 guests, 1 night.
