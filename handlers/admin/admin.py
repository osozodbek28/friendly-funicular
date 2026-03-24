from aiogram import F, Router
from aiogram.types import Message, CallbackQuery
from keyboards.reply import admin_panel_menu, start_reply_admin
from keyboards.inline import users_inline, role_inline, users_message_inline
from filters.filter import RoleFilter
from aiogram.fsm.context import FSMContext
from states.add_states import AdsState
from states.admin_message import AdminMessageState
router=Router()

@router.message(F.text=="🛠 Admin panel",RoleFilter("Admin"))
async def admin_panel(msg:Message):
    await msg.answer("Admin panelga xush kelibsiz",reply_markup=admin_panel_menu())

@router.message(F.text==("👥 Userlar"), RoleFilter("Admin"))
async def show_users(message: Message, db):
    users = await db.get_users()

    if not users:
        await message.answer("Userlar yo‘q")
        return

    await message.answer(
        "👥 Userlar ro‘yxati:",
        reply_markup=users_inline(users)
    )

@router.callback_query(F.data.startswith("user_"),RoleFilter("Admin"))
async def choose_role(callback: CallbackQuery):
    telegram_id = int(callback.data.split("_")[1]) #user_1716549072=> ["user","1716549072"]

    await callback.message.answer(
        "🔄 Role tanlang:",
        reply_markup=role_inline(telegram_id)
    )
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith("setrole_"),RoleFilter("Admin"))
async def set_role(callback: CallbackQuery, db):
    _, role, telegram_id = callback.data.split("_")

    await db.set_user_role(
        telegram_id=int(telegram_id),
        role=role
    )

    await callback.message.edit_text(
        f"✅ User roli `{role}` ga o‘zgartirildi"
    )
    await callback.answer("Role yangilandi")

@router.message(F.text=="⬅️ Orqaga", RoleFilter("Admin"))
async def admin_back(msg: Message):
    await msg.answer("Asosiy menyu:", reply_markup=start_reply_admin())

async def broadcasting(bot, users, message):
    success = 0
    failed = 0
    for user in users:
        telegram_id = int(user["telegram_id"])
        try:

            # Rasm + matn
            if message.photo:
                await bot.send_photo(
                    chat_id=telegram_id,
                    photo=message.photo[-1].file_id,
                    caption=message.caption
                )

            # Video + matn
            elif message.video:
                await bot.send_video(
                    chat_id=telegram_id,
                    video=message.video.file_id,
                    caption=message.caption
                )
            else:
                await bot.send_message(
                    chat_id=telegram_id,
                    text=message.text
                )

            success += 1

        except Exception:
            failed += 1

    return success, failed

@router.message(F.text == "📢 Reklama", RoleFilter("Admin"))
async def reklama(msg: Message, state: FSMContext):
    
    await msg.answer("📢 Reklama yuborish uchun rasm, video yoki matn yuboring:")
    
    await state.set_state(AdsState.waiting_for_ads)

@router.message(AdsState.waiting_for_ads)
async def reklama(msg:Message,state:FSMContext,db):
    users= await db.get_users_telegram_id()
    message=msg
    success, failed = await broadcasting(
        msg.bot,
        users,
        message
    )

    await msg.answer(
        f"📊 Reklama natijasi:\n"
        f"✅ Yuborildi: {success}\n"
        f"❌ Yuborilmadi: {failed}"
    )
    await state.clear()

@router.message(F.text == "✉️ Userga xabar", RoleFilter("Admin"))
async def message_to_user_start(msg: Message, db):
    users = await db.get_users()
    if not users:
        await msg.answer("Userlar topilmadi.")
        return
    await msg.answer(
        "Kimga xabar yuborasiz?",
        reply_markup=users_message_inline(users)
    )

@router.callback_query(F.data.startswith("msguser_"), RoleFilter("Admin"))
async def message_to_user_choose(callback: CallbackQuery, state: FSMContext):
    telegram_id = int(callback.data.split("_")[1])
    await state.update_data(target_user_id=telegram_id)
    await state.set_state(AdminMessageState.waiting_for_message)
    await callback.message.answer("Yuboriladigan xabarni (matn/rasm/video) yuboring:")
    await callback.answer()

@router.message(AdminMessageState.waiting_for_message, RoleFilter("Admin"))
async def message_to_user_send(msg: Message, state: FSMContext):
    data = await state.get_data()
    target_user_id = data.get("target_user_id")
    if not target_user_id:
        await state.clear()
        await msg.answer("User topilmadi. Qaytadan urinib ko'ring.")
        return

    if msg.photo:
        await msg.bot.send_photo(
            chat_id=target_user_id,
            photo=msg.photo[-1].file_id,
            caption=msg.caption
        )
    elif msg.video:
        await msg.bot.send_video(
            chat_id=target_user_id,
            video=msg.video.file_id,
            caption=msg.caption
        )
    elif msg.text:
        await msg.bot.send_message(
            chat_id=target_user_id,
            text=msg.text
        )
    else:
        await msg.answer("Faqat matn, rasm yoki video yuboring.")
        return

    await msg.answer("✅ Xabar yuborildi.")
    await state.clear()

@router.callback_query(F.data.startswith("confirm_order_"), RoleFilter("Admin"))
async def confirm_order(callback: CallbackQuery, db):
    _, _, order_id, user_tg_id = callback.data.split("_")
    order_id = int(order_id)
    user_tg_id = int(user_tg_id)

    await db.set_order_status(order_id, "approved")

    await callback.bot.send_message(
        chat_id=user_tg_id,
        text=(
            "✅ Buyurtmangiz admin tomonidan tasdiqlandi!\n"
            "Holat: buyurtma tez orada tayyor bo'ladi."
        )
    )

    await callback.message.edit_text(
        "✅ Buyurtma tasdiqlandi.",
        reply_markup=None
    )
    await callback.answer("Tasdiqlandi")
