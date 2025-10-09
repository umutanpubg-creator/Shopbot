# bot.py
# Gereksinim: pip install python-telegram-bot==22.5
import json
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# === BURAYA KENDİ TOKEN VE ADMIN ID'Nİ YAZ ===
TOKEN = "8358254582:AAFKHPXlC634xfllJ2KE-hBoslzyPjUcAHU"
ADMIN_ID = 7279061074  # kendi telegram numeric user ID (ör: 7279061074)

URUN_DOSYA = "urunler.json"

# --- Basit dosya okuma/yazma (otomatik oluşturur) ---
def urunleri_oku():
    if not os.path.exists(URUN_DOSYA):
        with open(URUN_DOSYA, "w", encoding="utf-8") as f:
            json.dump([], f, ensure_ascii=False, indent=2)
        return []
    with open(URUN_DOSYA, "r", encoding="utf-8") as f:
        return json.load(f)

def urunleri_yaz(veri):
    with open(URUN_DOSYA, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=2)

# --- Yardım: admin kontrolü decorator benzeri ---
def is_admin(user_id):
    return user_id == ADMIN_ID

# --- /start komutu: normal kullanıcıya ürün listesi gösterir ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    urunler = urunleri_oku()
    if not urunler:
        await update.message.reply_text("Mağazamızda henüz ürün yok.")
        return
    text_lines = ["Mağazamızdaki ürünler:"]
    for u in urunler:
        text_lines.append(f"- {u['isim']}: {u['fiyat']} TL")
    await update.message.reply_text("\n".join(text_lines))

# --- /panel komutu: sadece admin için butonlu panel ---
async def panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not is_admin(user_id):
        await update.message.reply_text("❌ Bu komutu kullanma yetkin yok.")
        return

    keyboard = [
        [InlineKeyboardButton("📦 Ürünleri Listele", callback_data="panel_list")],
        [InlineKeyboardButton("➕ Ürün Ekle", callback_data="panel_add")],
        [InlineKeyboardButton("🗑️ Ürün Sil", callback_data="panel_delete")],
        [InlineKeyboardButton("✏️ Fiyat Düzenle", callback_data="panel_edit")],
        [InlineKeyboardButton("❌ Kapat", callback_data="panel_close")],
    ]
    await update.message.reply_text("👑 Admin Paneli", reply_markup=InlineKeyboardMarkup(keyboard))

# --- Callback query handler: panel butonları ---
async def panel_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    if not is_admin(user_id):
        await query.edit_message_text("❌ Bu komutu kullanma yetkin yok.")
        return

    data = query.data

    if data == "panel_list":
        urunler = urunleri_oku()
        if not urunler:
            await query.edit_message_text("📭 Ürün yok.")
            return
        lines = ["📦 Mevcut ürünler:"]
        for u in urunler:
            lines.append(f"- {u['isim']}: {u['fiyat']} TL")
        await query.edit_message_text("\n".join(lines))
        return

    if data == "panel_add":
        # set state: admin is adding, expect a message "isim;fiyat"
        context.user_data["state"] = "adding"
        await query.edit_message_text(
            "➕ Ürün ekleme moduna girdin.\nLütfen yeni ürünü şu formatta gönder:\n\nisim;fiyat\n\nÖrn: Tişört;150"
        )
        return

    if data == "panel_delete":
        urunler = urunleri_oku()
        if not urunler:
            await query.edit_message_text("Silinecek ürün yok.")
            return
        # show buttons for each product
        keyboard = [[InlineKeyboardButton(u["isim"], callback_data=f"delete::{u['isim']}")] for u in urunler]
        keyboard.append([InlineKeyboardButton("🔙 Geri", callback_data="panel_back")])
        await query.edit_message_text("🗑️ Silmek istediğin ürünü seç:", reply_markup=InlineKeyboardMarkup(keyboard))
        return

    if data.startswith("delete::"):
        isim = data.split("::", 1)[1]
        urunler = urunleri_oku()
        yeni = [u for u in urunler if u["isim"] != isim]
        urunleri_yaz(yeni)
        await query.edit_message_text(f"✅ '{isim}' ürünü silindi.")
        return

    if data == "panel_edit":
        urunler = urunleri_oku()
        if not urunler:
            await query.edit_message_text("Düzenlenecek ürün yok.")
            return
        keyboard = [[InlineKeyboardButton(u["isim"], callback_data=f"edit::{u['isim']}")] for u in urunler]
        keyboard.append([InlineKeyboardButton("🔙 Geri", callback_data="panel_back")])
        await query.edit_message_text("✏️ Fiyatını değiştirmek istediğin ürünü seç:", reply_markup=InlineKeyboardMarkup(keyboard))
        return

    if data.startswith("edit::"):
        isim = data.split("::", 1)[1]
        context.user_data["state"] = "editing"
        context.user_data["edit_target"] = isim
        await query.edit_message_text(f"✏️ '{isim}' için yeni fiyatı gönder (sadece sayı).")
        return

    if data == "panel_back":
        # go back to main panel
        await query.edit_message_text("👑 Admin Paneli (ana menü)", reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("📦 Ürünleri Listele", callback_data="panel_list")],
            [InlineKeyboardButton("➕ Ürün Ekle", callback_data="panel_add")],
            [InlineKeyboardButton("🗑️ Ürün Sil", callback_data="panel_delete")],
            [InlineKeyboardButton("✏️ Fiyat Düzenle", callback_data="panel_edit")],
            [InlineKeyboardButton("❌ Kapat", callback_data="panel_close")],
        ]))
        return

    if data == "panel_close":
        await query.edit_message_text("Panel kapatıldı ✔️")
        return

# --- Mesaj handler: admin'ın metin cevapları ile ekleme/düzenleme ---
async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not is_admin(user_id):
        # opsiyonel: normal kullanıcı mesajları için başka davranış
        return

    state = context.user_data.get("state")
    text = (update.message.text or "").strip()

    # EKLEME: beklenen format: isim;fiyat
    if state == "adding":
        if ";" not in text:
            await update.message.reply_text("Format yanlış. Lütfen: isim;fiyat  (örn: Kupa;80)")
            return
        isim, fiyat_raw = map(str.strip, text.split(";", 1))
        try:
            fiyat = int(fiyat_raw)
        except ValueError:
            await update.message.reply_text("Fiyat sayı olmalı. Tekrar dene.")
            return
        urunler = urunleri_oku()
        # önceden varsa üzerine yazma; isme göre eşleşme
        if any(u["isim"] == isim for u in urunler):
            await update.message.reply_text("Bu isimde zaten ürün var. Farklı isimle deneyin veya fiyatı /fiyat komutuyla değiştirin.")
            context.user_data.pop("state", None)
            return
        urunler.append({"isim": isim, "fiyat": fiyat})
        urunleri_yaz(urunler)
        await update.message.reply_text(f"✅ '{isim}' eklendi. Fiyat: {fiyat} TL")
        context.user_data.pop("state", None)
        return

    # DÜZENLEME: önce hedef seçildi, state == editing -> mesaj bekliyor yeni fiyat
    if state == "editing":
        hedef = context.user_data.get("edit_target")
        if not hedef:
            await update.message.reply_text("Hedef ürün bulunamadı. İşlem iptal edildi.")
            context.user_data.pop("state", None)
            context.user_data.pop("edit_target", None)
            return
        try:
            yeni_fiyat = int(text)
        except ValueError:
            await update.message.reply_text("Fiyat sayı olmalı. Tekrar dene.")
            return
        urunler = urunleri_oku()
        changed = False
        for u in urunler:
            if u["isim"] == hedef:
                u["fiyat"] = yeni_fiyat
                changed = True
                break
        if changed:
            urunleri_yaz(urunler)
            await update.message.reply_text(f"✅ '{hedef}' fiyatı {yeni_fiyat} TL olarak güncellendi.")
        else:
            await update.message.reply_text("Ürün bulunamadı. Belki silinmiş olabilir.")
        context.user_data.pop("state", None)
        context.user_data.pop("edit_target", None)
        return

    # eğer hiçbir state yoksa normal mesajlara cevap verme (opsiyonel)
    # await update.message.reply_text("Admin panelde değilken bu bot mesajlarını dikkate almıyor.")

# --- Ana fonksiyon ---
def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("panel", panel))
    app.add_handler(CallbackQueryHandler(panel_callback))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_handler))

    print("Bot çalışıyor...")
    app.run_polling()

if __name__ == "__main__":
    main()