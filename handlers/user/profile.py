from aiogram import F,Router
from aiogram.types import Message

router=Router()

@router.message(F.text=="👤 Profile")
async def profile(msg:Message,db):
    data= await db.user_profile(msg.from_user.id)
    if not data:
        await msg.answer("Profil topilmadi. Iltimos, ro'yxatdan o'ting.")
        return
    await msg.answer(
        "👤 Profil\n"
        "━━━━━━━━━━━━━━\n"
        f"👤 Ism: {data['name']}\n"
        f"👥 Familya: {data['surename']}\n"
        f"🎂 Yosh: {data['age']}\n"
        f"📞 Telefon: {data['phone']}\n"
        f"🎯 Rol: {data['role'] or '-'}"
    )
