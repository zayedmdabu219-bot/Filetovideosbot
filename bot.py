import os
import tempfile
import mimetypes
from pathlib import Path
from pyrogram import Client, filters
from pyrogram.types import Message

API_ID = int(os.environ["API_ID"])
API_HASH = os.environ["API_HASH"]
BOT_TOKEN = os.environ["BOT_TOKEN"]

VIDEO_EXT = {".mp4",".mkv",".mov",".avi",".webm",".flv",".wmv",".m4v",".3gp",".3g2",".mpg",".mpeg",".ts",".mts",".m2ts",".vob",".ogv",".gifv",".f4v",".rm",".rmvb",".asf",".divx"}
IMAGE_EXT = {".jpg",".jpeg",".png",".gif",".webp",".bmp",".tiff",".tif",".svg",".heic",".heif",".avif",".ico",".jfif",".pjpeg",".pjp",".apng"}

app = Client("bot", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)

@app.on_message(filters.command("start") & filters.private)
async def start(client, message: Message):
    await message.reply_text("স্বাগতম!\nভিডিও বা ছবি পাঠালে ফাইল পাবেন।\nভিডিও বা ছবির ফাইল পাঠালে ভিডিও বা ছবি পাবেন।")

@app.on_message((filters.video | filters.animation | filters.photo) & filters.private)
async def media_to_file(client, message: Message):
    media = message.video or message.animation or message.photo
    filename = Path(getattr(media, "file_name", None) or ("photo.jpg" if message.photo else "video.mp4")).name
    status = await message.reply_text("অপেক্ষা করুন, ফাইল বানাচ্ছি...")
    try:
        with tempfile.TemporaryDirectory() as temp:
            path = str(Path(temp) / filename)
            await message.download(file_name=path)
            await message.reply_document(document=path, file_name=filename)
        await status.delete()
    except Exception as e:
        await status.edit_text("সমস্যা হয়েছে: " + str(e))

@app.on_message(filters.document & filters.private)
async def file_to_media(client, message: Message):
    doc = message.document
    filename = Path(doc.file_name or "file").name
    ext = Path(filename).suffix.lower()
    mime = doc.mime_type or mimetypes.guess_type(filename)[0] or ""
    is_video = ext in VIDEO_EXT or mime.startswith("video/")
    is_image = ext in IMAGE_EXT or mime.startswith("image/")
    if not is_video and not is_image:
        await message.reply_text("শুধু ভিডিও বা ছবির ফাইল পাঠান।")
        return
    status = await message.reply_text("অপেক্ষা করুন, বানাচ্ছি...")
    try:
        with tempfile.TemporaryDirectory() as temp:
            path = str(Path(temp) / filename)
            await message.download(file_name=path)
            if is_video:
                await message.reply_video(video=path, file_name=filename, supports_streaming=True)
            elif ext == ".gif":
                await message.reply_animation(animation=path, file_name=filename)
            else:
                await message.reply_photo(photo=path)
        await status.delete()
    except Exception as e:
        await status.edit_text("সমস্যা হয়েছে: " + str(e))

@app.on_message(filters.text & ~filters.command("start") & filters.private)
async def text_msg(client, message: Message):
    await message.reply_text("ভিডিও, ছবি, অথবা ভিডিও/ছবির ফাইল পাঠান।")

print("Bot is running...", flush=True)
app.run()
