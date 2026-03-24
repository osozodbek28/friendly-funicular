from aiogram.filters import CommandStart
from aiogram import Router
from aiogram.types import Message
from keyboards.reply import start_reply,register_reply,start_reply_admin
from filters.filter import RoleFilter
router=Router()

@router.message(CommandStart(),RoleFilter("Admin"))
async def start_handler_admin(msg:Message):
    await msg.answer(
        "Assalomu alaykum, admin! 👋\n"
        "Quyidagi menyudan foydalaning:",
        reply_markup=start_reply_admin()
    )

    
@router.message(CommandStart())
async def start_handler(msg:Message,db):
    if await db.is_user_exists(msg.from_user.id):
        await msg.answer(
            f"Assalomu alaykum, {msg.from_user.full_name}! 👋\n"
            "Kerakli bo'limni tanlang:",
            reply_markup=start_reply()
        )
    else:
        await msg.answer(
            f"Assalomu alaykum, {msg.from_user.full_name}! 👋\n"
            "Boshlash uchun ro'yxatdan o'ting:",
            reply_markup=register_reply()
        )
