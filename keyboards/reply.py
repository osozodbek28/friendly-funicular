from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

BACK_TEXT = "⬅️ Orqaga"

def register_reply():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📝 Register")]
        ],
        resize_keyboard=True
    )

def back_reply():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BACK_TEXT)]
        ],
        resize_keyboard=True
    )

def phone_request_reply():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📱 Telefon raqamni yuborish", request_contact=True)],
            [KeyboardButton(text=BACK_TEXT)]
        ],
        resize_keyboard=True
    )

def location_request_reply():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📍 Lokatsiyani yuborish", request_location=True)],
            [KeyboardButton(text=BACK_TEXT)]
        ],
        resize_keyboard=True
    )

def start_reply():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🛍 Mahsulotlar"),KeyboardButton(text="📦 Mening buyurtmalarim")],
            [KeyboardButton(text="👤 Profile"),KeyboardButton(text="🛒 Savatcha")]
        ],
        resize_keyboard=True
    )

def start_reply_admin():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🛍 Mahsulotlar"),KeyboardButton(text="📦 Mening buyurtmalarim")],
            [KeyboardButton(text="👤 Profile"),KeyboardButton(text="🛒 Savatcha")],
            [KeyboardButton(text="🛠 Admin panel")],
            [KeyboardButton(text="📢 Reklama")]
        ],
        resize_keyboard=True
    )



def admin_panel_menu():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="➕ Mahsulot qo‘shish")],
            [KeyboardButton(text="📋 Mahsulotlar(Admin)")],
            [KeyboardButton(text="👥 Userlar")],
            [KeyboardButton(text="✉️ Userga xabar")],
            [KeyboardButton(text="⬅️ Orqaga")]
        ],
        resize_keyboard=True
    )
