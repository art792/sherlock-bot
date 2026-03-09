import asyncio
import os
import json
import subprocess
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder

# Вставь свой токен ниже
TOKEN = '8565496288:AAHN64T54ZD9qnk_YU2ZK0FfcgApVw_7sMQ'
bot = Bot(token=TOKEN)
dp = Dispatcher()

# Папка для временных отчетов на сервере
REPORTS_DIR = "reports"
if not os.path.exists(REPORTS_DIR):
    os.makedirs(REPORTS_DIR)

@dp.message(Command("start"))
async def start_handler(message: types.Message):
    await message.answer("🔍 **Sherlock OSINT Bot готов!**\nПросто отправь мне никнейм, и я найду соцсети (Insta, TT, TG).")

@dp.message()
async def search_handler(message: types.Message):
    nickname = message.text.strip()
    
    # Защита от пустых или некорректных запросов
    if not nickname or len(nickname) < 3:
        return await message.answer("⚠️ Никнейм слишком короткий.")

    msg = await message.answer(f"🕵️‍♂️ Sherlock ищет `{nickname}` по 3000+ сайтам...\nЭто может занять до 2 минут.")

    # Команда для Maigret: -a (все сайты), --json (для парсинга), --pdf (для отчета)
    json_file = f"{REPORTS_DIR}/{nickname}.json"
    pdf_file = f"{REPORTS_DIR}/{nickname}.pdf"
    
    # Запускаем Maigret напрямую в системе Linux (Koyeb)
    cmd = f"maigret {nickname} -a --json {nickname} --pdf"
    
    try:
        process = await asyncio.create_subprocess_shell(cmd)
        await process.wait()

        # Парсим результаты для создания кнопок
        builder = InlineKeyboardBuilder()
        found_any = False

        if os.path.exists(json_file):
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            sites = data.get('sites', {})
            for site, info in sites.items():
                url = info.get('url_main')
                s_name = site.lower()
                
                # Фильтруем самые важные соцсети
                if any(x in s_name for x in ['instagram', 'tiktok', 'telegram', 'vk', 'facebook']):
                    builder.row(types.InlineKeyboardButton(text=f"📱 {site}", url=url))
                    found_any = True

            if found_any:
                await message.answer(f"✅ Найдено в соцсетях для `{nickname}`:", reply_markup=builder.as_markup())
            
            # Отправляем полный PDF файл
            if os.path.exists(pdf_file):
                document = types.FSInputFile(pdf_file)
                await bot.send_document(message.chat.id, document, caption=f"📄 Полный отчет по нику {nickname}")
            
            # Удаляем временные файлы, чтобы не забивать память сервера
            os.remove(json_file)
            if os.path.exists(pdf_file): os.remove(pdf_file)
            
        else:
            await message.answer(f"❌ По нику `{nickname}` ничего не найдено.")

    except Exception as e:
        await message.answer(f"⚠️ Произошла ошибка при поиске: {str(e)}")
    finally:
        await msg.delete()

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())