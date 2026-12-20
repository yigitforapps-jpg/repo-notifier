"""Yeni GitHub reposu oluşturulunca Discord kanalına mesaj gönderir.

Ortam değişkenleri:
  DISCORD_WEBHOOK_URL  (zorunlu) Discord webhook adresi
  GITHUB_USER          (zorunlu) GitHub kullanıcı adın
  GITHUB_TOKEN         (opsiyonel) özel repoları da görmek / limit için
  INTERVAL             (opsiyonel) saniye; verilirse sürekli çalışır (örn. 60)
"""
import json
import os
import sys
import time
import urllib.request

STATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "seen_repos.json")
WEBHOOK = os.environ.get("DISCORD_WEBHOOK_URL")
USER = os.environ.get("GITHUB_USER")
TOKEN = os.environ.get("GITHUB_TOKEN")


def http(url, data=None, headers=None):
    h = {"User-Agent": "repo-notifier", **(headers or {})}
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, timeout=20) as r:
        body = r.read()
        return json.loads(body) if body else None


def get_repos():
    headers = {"Accept": "application/vnd.github+json"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
        url = "https://api.github.com/user/repos?per_page=100&sort=created&affiliation=owner"
    else:
        url = f"https://api.github.com/users/{USER}/repos?per_page=100&sort=created"
    return http(url, headers=headers)


def notify(repo):
    embed = {
        "title": f"🆕 Yeni proje: {repo['name']}",
        "url": repo["html_url"],
        "description": repo.get("description") or "Açıklama yok.",
        "color": 0x5865F2,
        "fields": [
            {"name": "Dil", "value": repo.get("language") or "-", "inline": True},
            {"name": "Görünürlük", "value": "Özel" if repo["private"] else "Herkese açık", "inline": True},
        ],
        "author": {"name": repo["owner"]["login"], "icon_url": repo["owner"]["avatar_url"]},
        "timestamp": repo["created_at"],
    }
    http(WEBHOOK, json.dumps({"embeds": [embed]}).encode(), {"Content-Type": "application/json"})


def run_once():
    repos = get_repos()
    first_run = not os.path.exists(STATE)
    seen = set(json.load(open(STATE))) if not first_run else set()
    current = {r["id"] for r in repos}
    if first_run:  # eski repolar için spam yapma
        print(f"İlk çalıştırma: {len(current)} repo kaydedildi.")
    else:
        for r in sorted((r for r in repos if r["id"] not in seen), key=lambda r: r["created_at"]):
            notify(r)
            print("Gönderildi:", r["full_name"])
    json.dump(sorted(current | seen), open(STATE, "w"))


if __name__ == "__main__":
    if not WEBHOOK or not USER:
        sys.exit("DISCORD_WEBHOOK_URL ve GITHUB_USER ayarlanmalı.")
    interval = int(os.environ.get("INTERVAL", 0))
    while True:
        try:
            run_once()
        except Exception as e:
            print("Hata:", e)
        if not interval:
            break
        time.sleep(interval)
