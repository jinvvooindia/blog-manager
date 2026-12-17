"""네이버 블로그 RSS를 읽어 글 목록을 만든다. app.py(서버)와 GitHub Actions(data.json 갱신)가 함께 쓴다.

직접 실행하면 data.json을 갱신한다: python naver_rss.py
"""
import email.utils
import json
import re
import urllib.request
import xml.etree.ElementTree as ET

BLOGS = [
    {"id": "rriorriha", "name": "생활속 잡다한 궁금증", "url": "https://blog.naver.com/rriorriha"},
]


def _clean_link(link: str) -> str:
    if not link:
        return ""
    return link.split("?")[0]


def _format_pubdate(pub: str) -> str:
    if not pub:
        return ""
    try:
        dt = email.utils.parsedate_to_datetime(pub)
        return dt.strftime("%Y-%m-%d %H:%M")
    except Exception:
        return pub[:16]


def _clean_desc(desc: str) -> str:
    if not desc:
        return ""
    txt = re.sub(r"<[^>]+>", " ", desc)
    txt = re.sub(r"\s+", " ", txt).strip()
    return txt[:110] + ("..." if len(txt) > 110 else "")


def fetch_rss() -> dict:
    posts = []
    blog_meta = []
    for b in BLOGS:
        bid = b["id"]
        rss_url = f"https://rss.blog.naver.com/{bid}.xml"
        title = b["name"]
        count = 0
        try:
            req = urllib.request.Request(rss_url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=4) as resp:
                xml_bytes = resp.read()
            root = ET.fromstring(xml_bytes)
            ch = root.find("channel")
            if ch is not None:
                ch_title = ch.findtext("title")
                if ch_title:
                    title = ch_title.strip()
                items = ch.findall("item")
                count = len(items)
                for it in items:
                    posts.append({
                        "blog_id": bid,
                        "blog_name": title,
                        "title": (it.findtext("title") or "").strip(),
                        "link": _clean_link((it.findtext("link") or "").strip()),
                        "date": _format_pubdate((it.findtext("pubDate") or "").strip()),
                        "summary": _clean_desc(it.findtext("description") or ""),
                    })
        except Exception:
            pass
        blog_meta.append({"id": bid, "name": title, "url": b["url"], "rss_count": count})

    posts.sort(key=lambda x: x.get("date", ""), reverse=True)
    return {"blogs": blog_meta, "posts": posts}


if __name__ == "__main__":
    data = fetch_rss()
    # 네이버 접속이 실패해 글이 0개면 기존 data.json을 지우지 않는다
    if not data["posts"]:
        raise SystemExit("RSS에서 글을 못 가져와 data.json을 그대로 둡니다.")
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    print(f"data.json 갱신: 글 {len(data['posts'])}개")
