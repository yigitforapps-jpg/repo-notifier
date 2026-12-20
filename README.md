# GitHub → Discord yeni repo bildirimi

1. Discord: Kanal ayarları → Entegrasyonlar → Webhooklar → Yeni Webhook → URL'yi kopyala.
2. Çalıştır (PowerShell, sürekli, 60 sn'de bir kontrol):

```powershell
$env:DISCORD_WEBHOOK_URL="https://discord.com/api/webhooks/..."
$env:GITHUB_USER="kullanici_adin"
$env:INTERVAL="60"
python github_discord.py
```

İlk çalıştırma mevcut repoları kaydeder (mesaj atmaz); sonrasında yeni repo çıkınca mesaj gelir.
Özel repolar için `GITHUB_TOKEN` (repo okuma yetkili) ekle. `INTERVAL` vermezsen tek seferlik çalışır.
