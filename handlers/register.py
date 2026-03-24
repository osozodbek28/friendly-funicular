from aiogram import Router, F
from aiogram.types import Message
from states.register import RegisterState
from aiogram.fsm.context import FSMContext
from keyboards.reply import start_reply, register_reply, back_reply, phone_request_reply, BACK_TEXT

router=Router()

@router.message(F.text=="📝 Register")
async def register_start(msg:Message,state:FSMContext,db):
    if await db.is_user_exists(msg.from_user.id):
        await msg.answer(
            "✅ Siz allaqachon ro'yxatdan o'tgansiz.",
            reply_markup=start_reply()
        )
    else:
        await msg.answer(
            "📝 Ro'yxatdan o'tish uchun ismingizni kiriting:",
            reply_markup=back_reply()
        )
        await state.set_state(RegisterState.name)

@router.message(RegisterState.name, F.text == BACK_TEXT)
async def register_back_from_name(msg: Message, state: FSMContext):
    await state.clear()
    await msg.answer("Ro'yxatdan o'tish bekor qilindi.", reply_markup=register_reply())

@router.message(RegisterState.name)
async def register_name(msg:Message,state:FSMContext):
    await state.update_data(name=msg.text)
    await msg.answer("Familyangizni kiriting:", reply_markup=back_reply())
    await state.set_state(RegisterState.surename)

@router.message(RegisterState.surename, F.text == BACK_TEXT)
async def register_back_from_surename(msg: Message, state: FSMContext):
    await state.set_state(RegisterState.name)
    await msg.answer("Ismingizni kiriting:", reply_markup=back_reply())

@router.message(RegisterState.surename)
async def register_surename(msg:Message,state:FSMContext):
    await state.update_data(surename=msg.text)
    await msg.answer("Yoshingizni kiriting:", reply_markup=back_reply())
    await state.set_state(RegisterState.age)

@router.message(RegisterState.age, F.text == BACK_TEXT)
async def register_back_from_age(msg: Message, state: FSMContext):
    await state.set_state(RegisterState.surename)
    await msg.answer("Familyangizni kiriting:", reply_markup=back_reply())

@router.message(RegisterState.age)
async def register_age(msg:Message,state:FSMContext):
    if not msg.text.isdigit():
        await msg.answer("Yoshingizni faqat raqam bilan kiriting.")
        return
    await state.update_data(age=int(msg.text))
    await msg.answer(
        "Telefon raqamingizni kiriting yoki tugma orqali yuboring:",
        reply_markup=phone_request_reply()
    )
    await state.set_state(RegisterState.number)

@router.message(RegisterState.number, F.text == BACK_TEXT)
async def register_back_from_number(msg: Message, state: FSMContext):
    await state.set_state(RegisterState.age)
    await msg.answer("Yoshingizni kiriting:", reply_markup=back_reply())

@router.message(RegisterState.number)
async def register_number(msg:Message,state:FSMContext,db):
    if msg.contact and msg.contact.phone_number:
        phone_raw = msg.contact.phone_number.strip().replace(" ", "")
    elif msg.text:
        phone_raw = msg.text.strip().replace(" ", "")
    else:
        await msg.answer("Telefon raqamini yuboring.", reply_markup=phone_request_reply())
        return
    digits = phone_raw[1:] if phone_raw.startswith("+") else phone_raw
    if not digits.isdigit():
        await msg.answer("Telefon raqamini to'g'ri kiriting. Masalan: +998901234567")
        return
    await state.update_data(number=phone_raw)
    
    data=await state.get_data()
    await msg.answer(
        text=(
            "✅ Ma'lumotlaringiz:\n"
            f"👤 Ism: {data['name']}\n"
            f"👥 Familya: {data['surename']}\n"
            f"🎂 Yosh: {data['age']}\n"
            f"📞 Telefon: {data['number']}\n"
        )
    )
    await db.add_user(msg.from_user.id,data["name"],data["surename"],data["age"],data["number"])
    await msg.answer(
        "🎉 Siz muvaffaqiyatli ro'yxatdan o'tdingiz!",
        reply_markup=start_reply()
    )

    await state.clear()
