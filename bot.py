import logging
import os
import random

from telegram import Update, InlineQueryResultArticle, InputTextMessageContent
from telegram.ext import Application, CommandHandler, InlineQueryHandler, ContextTypes

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
log = logging.getLogger(__name__)

ON = "🟦"
OFF = "⬛"

FONT = {
    "A":["01110","10001","10001","11111","10001","10001","10001"],
    "B":["11110","10001","10001","11110","10001","10001","11110"],
    "C":["01111","10000","10000","10000","10000","10000","01111"],
    "D":["11110","10001","10001","10001","10001","10001","11110"],
    "E":["11111","10000","10000","11110","10000","10000","11111"],
    "F":["11111","10000","10000","11110","10000","10000","10000"],
    "G":["01111","10000","10000","10111","10001","10001","01111"],
    "H":["10001","10001","10001","11111","10001","10001","10001"],
    "I":["11111","00100","00100","00100","00100","00100","11111"],
    "J":["00111","00010","00010","00010","10010","10010","01100"],
    "K":["10001","10010","10100","11000","10100","10010","10001"],
    "L":["10000","10000","10000","10000","10000","10000","11111"],
    "M":["10001","11011","10101","10101","10001","10001","10001"],
    "N":["10001","11001","10101","10011","10001","10001","10001"],
    "O":["01110","10001","10001","10001","10001","10001","01110"],
    "P":["11110","10001","10001","11110","10000","10000","10000"],
    "Q":["01110","10001","10001","10001","10101","10010","01101"],
    "R":["11110","10001","10001","11110","10100","10010","10001"],
    "S":["01111","10000","10000","01110","00001","00001","11110"],
    "T":["11111","00100","00100","00100","00100","00100","00100"],
    "U":["10001","10001","10001","10001","10001","10001","01110"],
    "V":["10001","10001","10001","10001","10001","01010","00100"],
    "W":["10001","10001","10001","10101","10101","10101","01010"],
    "X":["10001","10001","01010","00100","01010","10001","10001"],
    "Y":["10001","10001","01010","00100","00100","00100","00100"],
    "Z":["11111","00001","00010","00100","01000","10000","11111"],
    "0":["01110","10001","10011","10101","11001","10001","01110"],
    "1":["00100","01100","00100","00100","00100","00100","01110"],
    "2":["01110","10001","00001","00010","00100","01000","11111"],
    "3":["11110","00001","00001","01110","00001","00001","11110"],
    "4":["00010","00110","01010","10010","11111","00010","00010"],
    "5":["11111","10000","10000","11110","00001","00001","11110"],
    "6":["01110","10000","10000","11110","10001","10001","01110"],
    "7":["11111","00001","00010","00100","01000","01000","01000"],
    "8":["01110","10001","10001","01110","10001","10001","01110"],
    "9":["01110","10001","10001","01111","00001","00001","01110"],
    "!":["00100","00100","00100","00100","00100","00000","00100"],
    "?":["01110","10001","00001","00010","00100","00000","00100"],
    ".":["00000","00000","00000","00000","00000","00110","00110"],
    "-":["00000","00000","00000","11111","00000","00000","00000"],
    ":":["00000","00110","00110","00000","00110","00110","00000"],
}
TRANSLIT = {
    "А":"A","Б":"B","В":"B","Г":"Г","Д":"D","Е":"E","Ё":"E","Ж":"X",
    "З":"3","И":"N","Й":"N","К":"K","Л":"L","М":"M","Н":"H","О":"O",
    "П":"N","Р":"P","С":"C","Т":"T","У":"Y","Ф":"O","Х":"X","Ц":"U",
    "Ч":"4","Ш":"W","Щ":"W","Ъ":"","Ы":"B","Ь":"","Э":"E","Ю":"O","Я":"R",
}
ART = {
    "heart":"⬛🟥⬛⬛⬛🟥⬛\n🟥🟥🟥⬛🟥🟥🟥\n🟥🟥🟥🟥🟥🟥🟥\n⬛🟥🟥🟥🟥🟥⬛\n⬛⬛🟥🟥🟥⬛⬛\n⬛⬛⬛🟥⬛⬛⬛",
    "cat":"⬛⬛🐱⬛⬛🐱⬛⬛\n⬛🐱🟨🟨🟨🟨🐱⬛\n🐱🟨⬛🟨⬛🟨⬛🐱\n🐱🟨🟨⬛🟨🟨🟨🐱\n⬛🐱🟨🟨🟨🟨🐱⬛\n⬛⬛🐱🐱🐱🐱⬛⬛",
    "smile":"⬛🟨🟨🟨🟨🟨⬛\n🟨⬛⬛🟨⬛⬛🟨\n🟨⬛⬛🟨⬛⬛🟨\n🟨🟨⬛⬛⬛🟨🟨\n⬛🟨🟨🟨🟨🟨⬛",
    "star":"⬛⬛⬛⭐⬛⬛⬛\n⬛⬛⭐🟨⭐⬛⬛\n⭐⭐🟨🟨🟨⭐⭐\n⬛⭐🟨🟨🟨⭐⬛\n⬛⭐🟨⬛🟨⭐⬛\n⭐⬛⬛⬛⬛⬛⭐",
    "house":"⬛⬛⬛🏠⬛⬛⬛\n⬛⬛🟥🟥🟥⬛⬛\n⬛🟥🟥🟥🟥🟥⬛\n🟫🟫🟫🟫🟫🟫🟫\n🟫⬜⬜🟫⬜⬜🟫\n🟫⬜⬜🟫⬜⬜🟫",
}

def make_text_art(value: str) -> str:
    value = "".join(TRANSLIT.get(ch, ch) for ch in value.upper())[:18]
    if not value:
        return "Напиши текст после команды, например: /text HELLO"
    rows = []
    for y in range(7):
        row = []
        for ch in value:
            glyph = FONT.get(ch, ["00000"] * 7)
            row.append(" ".join(ON if bit == "1" else OFF for bit in glyph[y]))
            row.append("⬛")
        rows.append("".join(row).rstrip("⬛"))
    return "\n".join(rows)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎨 Привет! Я EMOJI ART BOT. Рисую фигурки и надписи из эмодзи.\n\n"
        "Команды:\n/text слово или фраза — надпись из эмодзи\n"
        "/draw heart — сердце\n/draw cat — котик\n/draw smile — улыбка\n"
        "/draw star — звезда\n/draw house — дом\n/random — случайный рисунок\n/help — помощь\n\n"
        "В чате с другом напиши @имя_бота heart или @имя_бота text привет"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await start(update, context)

async def text_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    value = " ".join(context.args)
    if not value:
        await update.message.reply_text("Пример: /text ПРИВЕТ")
        return
    await update.message.reply_text(make_text_art(value))

async def draw_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    name = context.args[0].lower() if context.args else ""
    aliases = {"сердце":"heart","кот":"cat","котик":"cat","улыбка":"smile","звезда":"star","дом":"house"}
    name = aliases.get(name, name)
    if name not in ART:
        await update.message.reply_text("Я знаю: heart, cat, smile, star, house. Например: /draw heart")
        return
    await update.message.reply_text(ART[name])

async def random_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    name = random.choice(list(ART))
    await update.message.reply_text(f"🎲 {name}\n{ART[name]}")

async def inline_query(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = (update.inline_query.query or "").strip()
    if not query:
        text = "🎨 Напиши: heart, cat, smile, star, house или text привет"
        title = "Как пользоваться EMOJI ART BOT"
    else:
        parts = query.split(maxsplit=1)
        command = parts[0].lower()
        aliases = {"сердце":"heart","кот":"cat","котик":"cat","улыбка":"smile","звезда":"star","дом":"house"}
        command = aliases.get(command, command)
        if command == "random":
            command = random.choice(list(ART))
        if command in ART and len(parts) == 1:
            text = ART[command]
            title = f"Рисунок: {command}"
        elif command in ("text", "текст") and len(parts) > 1:
            text = make_text_art(parts[1])
            title = f"Надпись: {parts[1][:30]}"
        elif command in FONT or len(parts) == 1:
            text = make_text_art(query)
            title = f"Надпись: {query[:30]}"
        else:
            text = "Попробуй: heart, cat, smile, star, house или text привет"
            title = "Подсказка по рисункам"
    result = InlineQueryResultArticle(
        id="emoji_art_result",
        title=title,
        description="Нажми, чтобы отправить рисунок в чат",
        input_message_content=InputTextMessageContent(text),
    )
    await update.inline_query.answer([result], cache_time=1, is_personal=True)

def main():
    token = os.getenv("BOT_TOKEN")
    public_url = os.getenv("RENDER_EXTERNAL_URL")
    port = int(os.getenv("PORT", "10000"))
    if not token:
        raise RuntimeError("Не задан BOT_TOKEN в Environment Variables.")
    if not public_url:
        raise RuntimeError("Render не передал RENDER_EXTERNAL_URL.")
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("text", text_command))
    app.add_handler(CommandHandler("draw", draw_command))
    app.add_handler(CommandHandler("random", random_command))
    app.add_handler(InlineQueryHandler(inline_query))
    log.info("Starting EMOJI ART BOT in webhook mode")
    app.run_webhook(
        listen="0.0.0.0",
        port=port,
        url_path=token,
        webhook_url=f"{public_url.rstrip('/')}/{token}",
        allowed_updates=Update.ALL_TYPES,
    )

if __name__ == "__main__":
    main()
