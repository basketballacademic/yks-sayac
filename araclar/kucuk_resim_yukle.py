"""Üretilen küçük resmi YouTube'daki aktif canlı yayına yükler.

Gerekli ortam değişkenleri (GitHub depo gizli anahtarları):
  YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
İsteğe bağlı:
  YT_VIDEO_ID  -> verilirse aktif yayın aranmaz, doğrudan bu videoya yüklenir.
Sadece Python standart kütüphanesi kullanır.
"""
import json
import os
import sys
import urllib.parse
import urllib.request

RESIM = sys.argv[1] if len(sys.argv) > 1 else "kucuk-resim.png"


def istek(url, veri=None, basliklar=None, yontem=None):
    req = urllib.request.Request(url, data=veri, headers=basliklar or {}, method=yontem)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        govde = e.read().decode(errors="replace")
        sys.exit(f"HATA {e.code} ({url.split('?')[0]}): {govde[:500]}")


def main():
    eksik = [k for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN") if not os.environ.get(k)]
    if eksik:
        print("YouTube bilgileri girilmemiş, yükleme atlandı:", ", ".join(eksik))
        return

    token = istek(
        "https://oauth2.googleapis.com/token",
        urllib.parse.urlencode({
            "client_id": os.environ["YT_CLIENT_ID"],
            "client_secret": os.environ["YT_CLIENT_SECRET"],
            "refresh_token": os.environ["YT_REFRESH_TOKEN"],
            "grant_type": "refresh_token",
        }).encode(),
        {"Content-Type": "application/x-www-form-urlencoded"},
    )["access_token"]
    yetki = {"Authorization": f"Bearer {token}"}

    video = os.environ.get("YT_VIDEO_ID", "").strip()
    if not video:
        yayinlar = istek(
            "https://www.googleapis.com/youtube/v3/liveBroadcasts?part=id,snippet"
            "&broadcastStatus=active&broadcastType=all&maxResults=5",
            basliklar=yetki,
        ).get("items", [])
        if not yayinlar:
            sys.exit("Şu an aktif canlı yayın bulunamadı. Yayın açıkken tekrar dene.")
        video = yayinlar[0]["id"]
        print("Aktif yayın:", yayinlar[0]["snippet"].get("title", ""), video)

    with open(RESIM, "rb") as f:
        veri = f.read()
    istek(
        f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={video}&uploadType=media",
        veri,
        {**yetki, "Content-Type": "image/png"},
        "POST",
    )
    print("Küçük resim yüklendi:", video)


if __name__ == "__main__":
    main()
