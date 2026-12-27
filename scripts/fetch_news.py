import json, os, re, datetime, urllib.request, xml.etree.ElementTree as ET
from html import unescape

SOURCES = [
    {"id": "baoquocte", "name": "Báo Thế giới & Việt Nam", "url": "https://baoquocte.vn/", "rss": "https://baoquocte.vn/rss/home.rss", "defaultCat": "Thế giới"},
    {"id": "vietnamplus", "name": "VietnamPlus (TTXVN)", "url": "https://www.vietnamplus.vn/", "rss": "https://www.vietnamplus.vn/rss/home.rss", "defaultCat": "Khu vực"},
    {"id": "nhandan", "name": "Báo Nhân Dân", "url": "https://nhandan.vn/", "rss": "https://nhandan.vn/rss/home.rss", "defaultCat": "Trong nước"},
    {"id": "asianews", "name": "AsiaNews", "url": "https://www.asianews.it/en", "rss": "https://www.asianews.it/index.php?l=en&art=&rss=1", "defaultCat": "Khu vực"},
    {"id": "vnexpress", "name": "VnExpress", "url": "https://vnexpress.net/", "rss": "https://vnexpress.net/rss/tin-moi-nhat.rss", "defaultCat": "Trong nước"},
    {"id": "qdnd", "name": "Báo QĐND", "url": "https://www.qdnd.vn/", "rss": "https://www.qdnd.vn/rss/tin-tuc.rss", "defaultCat": "Lực lượng vũ trang"},
    {"id": "vtv", "name": "VTV", "url": "https://vtv.vn/", "rss": "https://vtv.vn/rss/home.rss", "defaultCat": "Trong nước"},
]

def clean_html(text: str) -> str:
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", text or ""))).strip()

def detect_pillar(title: str, desc: str, default_cat: str) -> str:
    blob = f"{title} {desc}".lower()
    if any(k in blob for k in ["tổng bí thư", "chủ tịch nước", "thủ tướng", "chủ tịch quốc hội", "giáo hoàng", "nguyên thủ"]):
        return "Hoạt động các nguyên thủ"
    if any(k in blob for k in ["quốc phòng", "quân đội", "biên phòng", "hải quân", "an ninh mạng"]):
        return "Quốc phòng"
    if any(k in blob for k in ["ngoại giao", "đối ngoại", "liên hợp quốc", "apec", "hội nghị cấp cao"]):
        return "Đối ngoại"
    if any(k in blob for k in ["bộ chính trị", "nghị quyết", "đảng", "quốc hội", "dự luật"]):
        return "Chính trị"
    return "Quốc phòng" if default_cat == "Lực lượng vũ trang" else "Xã hội"

def parse_rss(src: dict, limit: int = 6) -> list:
    req = urllib.request.Request(src["rss"], headers={"User-Agent": "Mozilla/5.0 (compatible; WeeklyBriefBot/1.1)"})
    with urllib.request.urlopen(req, timeout=12) as resp:
        xml_text = resp.read().decode("utf-8", errors="ignore")
    root = ET.fromstring(xml_text)
    now_iso = datetime.date.today().isoformat()
    out = []
    for idx, node in enumerate(root.findall(".//item")[:limit], start=1):
        title = clean_html(node.findtext("title") or "")
        link = (node.findtext("link") or src["url"]).strip()
        desc = clean_html(node.findtext("description") or "")
        if not title:
            continue
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", desc) if s.strip()]
        out.append({
            "id": f"{src['id']}-{idx}-{now_iso}",
            "category": src["defaultCat"],
            "pillar": detect_pillar(title, desc, src["defaultCat"]),
            "date": now_iso,
            "sourceName": src["name"],
            "sourceUrl": link or src["url"],
            "selected": True,
            "title": title,
            "lead": sentences[0] if sentences else title,
            "context": " ".join(sentences[1:]) if len(sentences) > 1 else f"Cập nhật từ {src['name']}.",
        })
    return out

def main():
    os.makedirs("data", exist_ok=True)
    data_path = os.path.join("data", "news.json")
    existing = json.load(open(data_path, "r", encoding="utf-8")) if os.path.exists(data_path) else []
    if not isinstance(existing, list):
        existing = []
    fetched, stats = [], []
    for src in SOURCES:
        try:
            rows = parse_rss(src, limit=6)
            fetched.extend(rows)
            stats.append({"source": src["id"], "status": "OK", "count": len(rows)})
        except Exception as exc:
            stats.append({"source": src["id"], "status": "FALLBACK", "error": str(exc)[:120]})
    seen, merged = set(), []
    for item in fetched + existing:
        k = (item.get("title") or "").strip().lower()
        if not k or k in seen:
            continue
        seen.add(k)
        merged.append(item)
        if len(merged) >= 180:
            break
    json.dump(merged, open(data_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    meta = {"updatedAtUtc": datetime.datetime.now(datetime.timezone.utc).isoformat(), "totalItems": len(merged), "fetchedThisRun": len(fetched), "sources": stats}
    json.dump(meta, open(os.path.join("data", "sync_meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps(meta, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
