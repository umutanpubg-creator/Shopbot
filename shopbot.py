import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
import json
import os

# === AYARLAR ===
TOKEN = "8956614188:AAEm0vUxV6yLJOl_jsbeMSY4rfs8i_cPDFo"
ADMIN_ID = "8359722718"  # Kendi Telegram ID'nizi yazın

logging.basicConfig(level=logging.INFO)

# Aktif sohbetleri saklamak için
active_chats = {}  # {user_id: admin_id} veya {admin_id: user_id}

# === /start KOMUTU ===
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    
    # Eğer admin sohbet modundaysa ve /stop yazdıysa
    if update.message and update.message.text == "/stop" and update.effective_user.id == ADMIN_ID:
        await stop_chat(update, context)
        return
    
    welcome_text = (
        f"✨ Cloud botumyza hoş geldiniz {user.first_name}! ✨\n\n"
        f"Name hyzmat\n\n"
        f"👇 Aşağıdaki butonlardan birini seçin:"
    )
    
    keyboard = [
        [InlineKeyboardButton("🛒 Satilyan zatlar", callback_data="products")],
        [InlineKeyboardButton("👤 Admini çagyr", callback_data="call_admin")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(welcome_text, reply_markup=reply_markup)

# === BUTON TEPKİLERİ ===
async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    
    # === SATILAN ZATLAR ===
    if query.data == "products":
        text = "🛒 *Satilyan zatlar:*\n\nAşağıdaki kategorilerden birini seçin:"
        
        keyboard = [
            [InlineKeyboardButton("🛜 Vpnler", callback_data="vpn")],
            [InlineKeyboardButton("💻 Paneller", callback_data="panels")],
            [InlineKeyboardButton("💲 USDT, TON, RUBL", callback_data="crypto")],
            [InlineKeyboardButton("🔙 Geri", callback_data="back")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=reply_markup)
    
    # === VPNLER ===
    elif query.data == "vpn":
        text = (
            "🛜 *VPN Paketleri:*\n\n"
            "📦 Happ podpiska\n\n"
            "🔹 3 gün = 15 manat 💲\n"
            "🔹 1 hepde = 25 manat 💲\n"
            "🔹 1 ay = 90 manat 💲\n\n"
            "📩 Satın almak için admin bilen habarlaşyň!"
        )
        keyboard = [[InlineKeyboardButton("🔙 Geri", callback_data="products")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=reply_markup)
    
    # === PANELLER ===
    elif query.data == "panels":
        text = (
            "💻 *Panel Paketleri:*\n\n"
            "📦 Marzban panel\n\n"
            "🔹 1 ay 5 user = 100 manat 💲\n"
            "🔹 1 ay 10 user = 200 manat 💲\n"
            "🔹 1 ay 20 user = 300 manat 💲\n\n"
            "📌 Näçe user gerek bolsa, şoňa görä panel düzüp bolýar!\n\n"
            "📩 Satın almak için admin bilen habarlaşyň!"
        )
        keyboard = [[InlineKeyboardButton("🔙 Geri", callback_data="products")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=reply_markup)
    
    # === CRYPTO ===
    elif query.data == "crypto":
        text = (
            "💲 *Crypto Coin Bahalary:*\n\n"
            "🔹 1 USDT = 23 manat 💲\n"
            "🔹 1 TON = 42 manat 💲\n"
            "🔹 Rubl kurs = 3,3 kurs\n\n"
            "📩 Satın almak için admin bilen habarlaşyň!"
        )
        keyboard = [[InlineKeyboardButton("🔙 Geri", callback_data="products")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=reply_markup)
    
    # === ADMINI ÇAĞYR ===
    elif query.data == "call_admin":
        # Kullanıcı zaten adminle görüşüyorsa
        if user_id in active_chats:
            await query.edit_message_text("⏳ Siz zaten admin bilen habarlaşýaňyz!")
            return
        
        # Admin'e bildirim gönder
        admin_text = (
            f"📩 *Ýeni admin çağyryş!*\n\n"
            f"👤 Kullanıjy: {query.from_user.first_name}\n"
            f"🆔 ID: {user_id}\n"
            f"📌 @{query.from_user.username if query.from_user.username else 'username ýok'}\n\n"
            f"Söhbeti kabul etmek üçin /kabul_{user_id} komutyny ýazyň."
        )
        
        await context.bot.send_message(
            ADMIN_ID,
            admin_text,
            parse_mode="Markdown"
        )
        
        await query.edit_message_text(
            "✅ Admin'e bildiriş iberildi!\n"
            "⏳ Admin kabul edençä garaşyň..."
        )
    
    # === GERİ DÖN ===
    elif query.data == "back":
        welcome_text = (
            f"✨ Cloud botumyza hoş geldiniz! ✨\n\n"
            f"Name hyzmat\n\n"
            f"👇 Aşağıdaki butonlardan birini seçin:"
        )
        keyboard = [
            [InlineKeyboardButton("🛒 Satilyan zatlar", callback_data="products")],
            [InlineKeyboardButton("👤 Admini çagyr", callback_data="call_admin")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(welcome_text, reply_markup=reply_markup)

# === ADMIN KABUL KOMUTU ===
async def accept_chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ Bu komut ýalňyş!")
        return
    
    # /kabul_123456789 formatında
    command = update.message.text
    try:
        user_id = int(command.split("_")[1])
    except:
        await update.message.reply_text("⚠️ Näsaz komut. /kabul_123456789 görnüşinde ýazyň.")
        return
    
    # Admin ve kullanıcıyı eşleştir
    active_chats[ADMIN_ID] = user_id
    active_chats[user_id] = ADMIN_ID
    
    await update.message.reply_text(f"✅ Söhbet başlatyldy! ID: {user_id}")
    
    # Kullanıcıya bilgi ver
    await context.bot.send_message(
        user_id,
        "✅ Admin söhbeti kabul etdi!\n"
        "✍️ Indi admin bilen habarlaşyp bilersiňiz.\n\n"
        "❌ Söhbeti tamamlamak üçin /stop ýazyň."
    )

# === MESAJ YÖNLENDİRME ===
async def forward_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    message = update.message.text
    
    # Eğer kullanıcı adminle sohbet ediyorsa
    if user_id in active_chats:
        target_id = active_chats[user_id]
        
        # Admin'den kullanıcıya mesaj
        if user_id == ADMIN_ID:
            await context.bot.send_message(
                target_id,
                f"👤 Admin: {message}"
            )
            await update.message.reply_text("✅ Mesaj iberildi!")
        else:
            # Kullanıcıdan admin'e mesaj
            await context.bot.send_message(
                target_id,
                f"👤 {update.effective_user.first_name}: {message}"
            )
            await update.message.reply_text("✅ Mesaj admin'e iberildi!")
    else:
        # Sohbet yoksa uyar
        if user_id != ADMIN_ID:
            await update.message.reply_text(
                "⚠️ Siz hiç admin bilen habarlaşmaýaňyz.\n"
                "Admini çagyrmak üçin /start basyň."
            )

# === SOHBETİ DURDUR ===
async def stop_chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    
    if user_id == ADMIN_ID:
        # Admin stop yazdıysa, karşıdaki kullanıcıyı bul
        if ADMIN_ID in active_chats:
            target_id = active_chats[ADMIN_ID]
            
            # Kullanıcıya bilgi ver
            await context.bot.send_message(
                target_id,
                "❌ Söhbetdeşlik tamamlandy!\n"
                "Admin söhbeti tamamlady.\n\n"
                "Täzeden admini çagyrmak üçin /start basyň."
            )
            
            # Sohbeti temizle
            del active_chats[ADMIN_ID]
            del active_chats[target_id]
            
            await update.message.reply_text("✅ Söhbet tamamlandy!")
        else:
            await update.message.reply_text("⚠️ Hiç aktif söhbet ýok.")
    else:
        # Kullanıcı stop yazdıysa
        if user_id in active_chats:
            target_id = active_chats[user_id]
            
            await context.bot.send_message(
                target_id,
                f"❌ {update.effective_user.first_name} söhbeti tamamlady."
            )
            
            del active_chats[user_id]
            del active_chats[target_id]
            
            await update.message.reply_text("✅ Söhbet tamamlandy!")

# === MAIN ===
def main():
    app = Application.builder().token(TOKEN).build()
    
    # Komutlar
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("stop", stop_chat))
    
    # Admin kabul komutu (örn: /kabul_123456789)
    app.add_handler(MessageHandler(filters.Regex(r'^/kabul_\d+$'), accept_chat))
    
    # Butonlar
    app.add_handler(CallbackQueryHandler(button_callback))
    
    # Mesaj yönlendirme (admin ve kullanıcı arası)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, forward_message))
    
    # Botu başlat
    print("🚀 Bot çalışıyor...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
