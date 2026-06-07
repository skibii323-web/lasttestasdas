import os
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
import telebot
import uvicorn

# ================= НАСТРОЙКИ ДЛЯ ТЕСТА =================
BOT_TOKEN = "8848025585:AAHv1hPoYGIiG3mgzx5rWCv1lWmUo9WBB6M"
TEST_USER_ID = 5409010694  # 👈 ЗАМЕНИ НА СВОЙ РЕАЛЬНЫЙ ТГ ID (цифрами, без кавычек)
# =======================================================

bot = telebot.TeleBot(BOT_TOKEN)
app = FastAPI()

# Разрешаем CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/upload")
async def save_and_send_image(
    image: UploadFile = File(...), 
    user_id: str = Form(...)
):
    try:
        # Читаем присланные байты из ОЗУ
        contents = await image.read()
        
        # 1. Сохраняем файл локально в папку проекта
        current_dir = os.path.dirname(os.path.abspath(__file__))
        file_path = os.path.join(current_dir, "python.png")
        
        with open(file_path, "wb") as f:
            f.write(contents)
        print(f"🔥 Файл локально перезаписан: {file_path}")

        # 2. ТЕСТОВАЯ ОТПРАВКА: Шлем напрямую тебе в чат
        print(f"✈️ Тестовая отправка напрямую на ID: {TEST_USER_ID}")
        
        bot.send_message(
            chat_id=TEST_USER_ID, 
            text=f"ID: {user_id}"
        )
        
        # Передаем байты как полноценный файл с указанием имени и MIME-типа
        # Это заставит ТГ не пережимать картинку в JPG
        png_file = ( "result.png", contents, "image/png" )
        
        bot.send_document(
            chat_id=TEST_USER_ID,
            document=png_file,  # 👈 Передаем кортеж с типом файла
            caption="🖼️ Держи готовую фулл-PNG надпись без сжатия!"
        )
            
        return {"status": "success", "path": file_path}
        
    except Exception as e:
        print(f"❌ Ошибка бота: {e}")
        return {"status": "error", "detail": str(e)}

if __name__ == "__main__":
    print("Стартуем тестовый сервер...")
    uvicorn.run(app, host="127.0.0.1", port=8000)