from aiogram import F, Router
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from keyboards.inline import (
    shop_products_inline,
    cart_keyboard,
    payment_keyboard,
    order_confirm_keyboard,
    orders_history_keyboard,
)
from keyboards.reply import start_reply, start_reply_admin, location_request_reply, BACK_TEXT
from states.order import OrderState
from config import config
router=Router()

def _format_items(items):
    lines = []
    for item in items:
        qty = int(item.get("qty", 1))
        line_total = int(item["price"]) * qty
        lines.append(f"• {item['name']} x{qty} — {line_total} so'm")
    return "\n".join(lines)

@router.message(lambda msg: msg.text == "🛍 Mahsulotlar")
async def show_products(message: Message, db):
    products = await db.get_products()
    if not products:
        await message.answer("Hozircha mahsulotlar yo'q.")
        return
    await message.answer(
        "🛍 Mahsulotlar ro'yxati:",
        reply_markup=shop_products_inline(products)
    )

@router.callback_query(F.data.startswith("shop_"))
async def add_to_cart(call: CallbackQuery,db):

    product_id = int(call.data.split("_")[1])
    user_id = await db.get_user_id(call.from_user.id)
    if not user_id:
        await call.message.answer("Avval ro'yxatdan o'ting.")
        await call.answer()
        return

    await db.add_product_to_cart(int(user_id), product_id)

    await call.answer("Mahsulot savatchaga qo'shildi 🛒")

@router.message(F.text == "🛒 Savatcha")
async def show_cart(message: Message,db):
    user_id = await db.get_user_id(message.from_user.id)
    if not user_id:
        await message.answer("Avval ro'yxatdan o'ting.")
        return
    products, total = await db.get_cart_with_total(user_id)

    if not products:
        await message.answer("Savatcha bo'sh")
        return

    text = "🛒 Savatchangiz\n━━━━━━━━━━━━━━\n"
    text += _format_items(products)
    text += f"\n\n💰 Umumiy summa: {total} so'm"

    await message.answer(
        text,
        reply_markup=cart_keyboard(products)
    )

@router.message(F.text == "📦 Mening buyurtmalarim")
async def my_orders(message: Message,db):
    user_id = await db.get_user_id(message.from_user.id)
    if not user_id:
        await message.answer("Avval ro'yxatdan o'ting.")
        return
    orders = await db.get_user_orders(user_id)
    if not orders:
        await message.answer("📦 Buyurtmalar tarixi hozircha bo'sh.")
        return

    status_map = {
        "pending": "Tasdiqlanishni kutayapti",
        "approved": "Buyurtma admin tomonidan tasdiqlandi",
        "ordered": "Qabul qilindi",
    }

    blocks = ["📦 Buyurtmalar tarixi\n━━━━━━━━━━━━━━"]
    for order in orders:
        status_text = status_map.get(order["order_status"], order["order_status"])
        item_names = order["item_names"] or "-"
        blocks.append(
            "🧾 Buyurtma\n"
            f"🔖 Raqam: #{order['id']}\n"
            f"🧺 Mahsulotlar: {order['items_count']} ta\n"
            f"📦 Nomlar: {item_names}\n"
            f"💰 Umumiy summa: {order['total']} so'm\n"
            f"📌 Holat: {status_text}"
        )
    await message.answer(
        "\n\n".join(blocks),
        reply_markup=orders_history_keyboard()
    )

@router.callback_query(F.data == "clear_orders")
async def clear_orders(call: CallbackQuery, db):
    user_id = await db.get_user_id(call.from_user.id)
    if not user_id:
        await call.message.answer("Avval ro'yxatdan o'ting.")
        await call.answer()
        return

    await db.clear_user_orders(user_id)
    await call.message.answer("✅ Buyurtmalar tarixi tozalandi.")
    await call.answer()

@router.callback_query(F.data.startswith("remove_"))
async def rm_product(call:CallbackQuery,db):
    product_id=int(call.data.split("_")[1])
    user_id = await db.get_user_id(call.from_user.id)

    await db.remove_one_product(user_id,product_id)

    products = await db.get_cart_products(user_id)
    if not products:
        await call.message.answer("Savatcha bo'sh")
        await call.answer()
        return
    await call.message.answer(
        "🛒 Savatchangiz:",
        reply_markup=cart_keyboard(products)
    )
    await call.answer()

@router.callback_query(F.data.startswith("product_"))
async def product_info(call: CallbackQuery,db):
    product_id = int(call.data.split("_")[1])
    product = await db.get_product(product_id)
    if not product:
        await call.answer("Mahsulot topilmadi.", show_alert=True)
        return
    await call.message.answer(
        "🛍 Mahsulot haqida\n"
        "━━━━━━━━━━━━━━\n"
        f"📌 Nomi: {product['name']}\n"
        f"💵 Narxi: {product['price']} so'm\n"
        f"📝 Tavsif: {product['description'] or '-'}"
    )
    await call.answer()


@router.callback_query(F.data == "checkout")
async def checkout(call: CallbackQuery,db):
    user_id = await db.get_user_id(call.from_user.id)
    if not user_id:
        await call.message.answer("Avval ro'yxatdan o'ting.")
        return
    products, total = await db.get_cart_with_total(user_id)

    if not products:
        await call.message.answer("Savatchangiz bo'sh")
        return

    text = "🧾 Buyurtma xulosasi\n━━━━━━━━━━━━━━\n"
    text += _format_items(products)
    text += f"\n\n💰 Umumiy summa: {total} so'm"

    await call.message.answer(
        text,
        reply_markup=payment_keyboard()
    )

@router.callback_query(F.data == "pay_card")
async def pay_card(call: CallbackQuery,db,state:FSMContext):
    user_id = await db.get_user_id(call.from_user.id)
    order_id = await db.confirm_order(user_id, status="pending")
    if not order_id:
        await call.message.answer("Savatcha bo'sh.")
        return

    await call.message.answer(
        "💳 To'lov uchun karta:\n"
        f"{config.CARD_NUMBER}\n\n"
        f"Buyurtma №{order_id} uchun to'lovdan so‘ng lokatsiyangizni yuboring.",
        reply_markup=location_request_reply()
    )
    await state.update_data(order_id=order_id)
    await state.set_state(OrderState.waiting_for_location)

@router.message(OrderState.waiting_for_location, F.location)
async def order_location(message: Message, db, state: FSMContext):
    data = await state.get_data()
    order_id = data.get("order_id")
    if not order_id:
        await state.clear()
        await message.answer("Buyurtma topilmadi. Qaytadan urinib ko'ring.")
        return

    items = await db.get_order_items(order_id)
    total = await db.get_order_total(order_id)
    profile = await db.user_profile(message.from_user.id)
    admins = await db.get_admins_telegram_id()

    items_text = _format_items(items)
    user_full_name = f"{profile['name']} {profile['surename']}".strip() if profile else message.from_user.full_name
    phone = profile["phone"] if profile else "-"

    order_text = (
        "🆕 Yangi buyurtma\n"
        "━━━━━━━━━━━━━━\n"
        f"🧾 Buyurtma №{order_id}\n"
        f"👤 Mijoz: {user_full_name}\n"
        f"📞 Telefon: {phone}\n\n"
        f"{items_text}\n"
        f"\n💰 Umumiy summa: {total} so'm\n"
        "💳 To'lov: karta\n"
        "📍 Lokatsiya: yuborildi\n"
        "Iltimos, buyurtmani tasdiqlang."
    )

    for admin in admins:
        admin_id = int(admin["telegram_id"])
        await message.bot.send_message(
            chat_id=admin_id,
            text=order_text,
            reply_markup=order_confirm_keyboard(order_id, message.from_user.id)
        )
        await message.bot.send_location(
            chat_id=admin_id,
            latitude=message.location.latitude,
            longitude=message.location.longitude
        )

    await message.answer(
        "✅ Lokatsiya qabul qilindi.\n"
        "Buyurtmani qabul qilib olish uchun kalit so'zni yuboring."
    )
    await state.set_state(OrderState.waiting_for_key)

@router.message(OrderState.waiting_for_location, F.text == BACK_TEXT)
async def order_location_back(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Asosiy menyu:", reply_markup=start_reply())

@router.message(OrderState.waiting_for_key, F.text)
async def order_key(message: Message, db, state: FSMContext):
    key = message.text.strip()
    if not key:
        await message.answer("Kalit so'zni yuboring.")
        return

    data = await state.get_data()
    order_id = data.get("order_id")
    profile = await db.user_profile(message.from_user.id)
    admins = await db.get_admins_telegram_id()

    user_full_name = f"{profile['name']} {profile['surename']}".strip() if profile else message.from_user.full_name
    phone = profile["phone"] if profile else "-"

    key_text = (
        "🔐 Buyurtma uchun kalit so'zi\n"
        "━━━━━━━━━━━━━━\n"
        f"🧾 Buyurtma №{order_id}\n"
        f"👤 Mijoz: {user_full_name}\n"
        f"📞 Telefon: {phone}\n"
        f"🔑 Kalit: {key}"
    )

    for admin in admins:
        admin_id = int(admin["telegram_id"])
        await message.bot.send_message(chat_id=admin_id, text=key_text)

    role = await db.get_user_role(message.from_user.id)
    menu = start_reply_admin() if (role or "").lower() == "admin" else start_reply()

    await message.answer(
        "✅ Kalit so'zi qabul qilindi.\n"
        "Asosiy menyuga qaytdingiz.",
        reply_markup=menu
    )
    await state.clear()

@router.message(OrderState.waiting_for_location)
async def order_location_expected(message: Message):
    await message.answer(
        "Iltimos, lokatsiyani yuboring.",
        reply_markup=location_request_reply()
    )

@router.message(OrderState.waiting_for_key)
async def order_key_expected(message: Message):
    await message.answer("Kalit so'zni yuboring.")
