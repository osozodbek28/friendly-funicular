from aiogram.types import InlineKeyboardButton,InlineKeyboardMarkup

def users_inline(users):
    keyboard = []

    for user in users:
        keyboard.append([
            InlineKeyboardButton(
                text=f"{user['name']} ({user['role']})",
                callback_data=f"user_{user['telegram_id']}"
            )
        ])

    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def users_message_inline(users):
    keyboard = []
    for user in users:
        keyboard.append([
            InlineKeyboardButton(
                text=f"{user['name']} ({user['role']})",
                callback_data=f"msguser_{user['telegram_id']}"
            )
        ])
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def role_inline(telegram_id):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="👑 Admin",
                    callback_data=f"setrole_Admin_{telegram_id}"
                ),
                InlineKeyboardButton(
                    text="👤 User",
                    callback_data=f"setrole_user_{telegram_id}"
                )
            ]
        ]
    )


def products_inline(products):
    keyboard = []

    for product in products:
        keyboard.append([
            InlineKeyboardButton(
                text=f"{product['name']} - {product['price']} so'm",
                callback_data=f"adminproduct_{product['id']}"
            )
        ])
        

    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def shop_products_inline(products):
    keyboard = []
    for product in products:
        keyboard.append([
            InlineKeyboardButton(
                text=f"{product['name']} - {product['price']} so'm",
                callback_data=f"shop_{product['id']}"
            )
        ])
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def inline_action(product_id):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✏️ Tahrirlash",callback_data=f"edit_product_{product_id}"),
                InlineKeyboardButton(text="🗑 O'chirish",callback_data=f"delete_product_{product_id}")
            ]
        ]
    )

def cart_keyboard(products):

    keyboard = []

    for product in products:
        qty = product["qty"] if "qty" in product else 1
        keyboard.append([
            InlineKeyboardButton(
                text=f"{product['name']} x{qty} - {product['price']} so'm",
                callback_data=f"product_{product['id']}"
            ),
            InlineKeyboardButton(
                text="❌",
                callback_data=f"remove_{product['id']}"
            )
        ])

    keyboard.append([
        InlineKeyboardButton(
            text="✅ Buyurtma berish",
            callback_data="checkout"
        )
    ])

    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def payment_keyboard():

    keyboard = [
        [
            InlineKeyboardButton(
                text="💳 Karta orqali to'lov",
                callback_data="pay_card"
            )
        ],
    ]

    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def order_confirm_keyboard(order_id, user_tg_id):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ Tasdiqlash",
                    callback_data=f"confirm_order_{order_id}_{user_tg_id}"
                )
            ]
        ]
    )

def orders_history_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🧹 Tarixni tozalash",
                    callback_data="clear_orders"
                )
            ]
        ]
    )
