# Bee Baa Boo daily rhyme video

Every morning at 6 AM (India time) this makes one sing-along nursery rhyme video, publishes it on YouTube as a public, made-for-kids video, and sends it to your Telegram with the links. To make a video private again, run the **Change a video's privacy** workflow.

Everything is free:

| Part | Free tool | Free limit |
|---|---|---|
| Daily run | GitHub Actions in a private repo | About 2,000 minutes a month; each video takes about 5 to 10 |
| Pictures and animation | Drawn in code: characters, places, bouncing, blinking and singing mouths | No limit, no account |
| Singing | Kokoro voice (Apache-2.0), re-sung onto the tune | Runs inside the daily job |
| Music, lyrics, video | Made in code with numpy, Pillow and FFmpeg | No limit |
| Delivery | A Telegram bot | No limit |

GitHub doesn't charge for this on its free plan as long as you don't add a payment card. If the monthly minutes ever run out, that day's run just doesn't happen.

## Setup (about 15 minutes, once)

### 1. Telegram bot
1. In Telegram, open **@BotFather**, send `/newbot`, and pick a name such as *Bee Baa Boo Videos*.
2. BotFather replies with a **bot token**. Keep it private.
3. Open your new bot and send it any message, like "hi".
4. In a browser, open `https://api.telegram.org/bot<YOUR TOKEN>/getUpdates`, replacing `<YOUR TOKEN>` with your token. Find `"chat":{"id":` and copy the number after it. That's your **chat id**.

### 2. GitHub (the daily run)
1. Create a new **private** repository called `bee-baa-boo-daily`, with nothing in it.
2. Put these files in it. From a terminal on your Mac:
   ```
   cd bee-baa-boo-daily
   git remote add origin https://github.com/Nirwana206/bee-baa-boo-daily.git
   git push -u origin main
   ```
3. In the repository, open **Settings → Secrets and variables → Actions → New repository secret** and add two secrets:
   - `TELEGRAM_BOT_TOKEN`: the bot token
   - `TELEGRAM_CHAT_ID`: the chat id

### 3. First video
Open the **Actions** tab, choose **Daily rhyme video**, then press **Run workflow**. You can type a rhyme such as `twinkle`, or leave the box blank for today's pick. Within about 10 minutes, the video arrives in Telegram, followed by a message with a ready YouTube title, description and tags.

From then on, it runs by itself every day. GitHub sometimes starts scheduled runs a little late when it's busy.

## Rhymes included
These are all traditional and public domain, sung to their traditional tunes:

- `twinkle`
- `baa-baa`
- `mary-lamb`
- `row-boat`
- `hot-cross-buns`
- `london-bridge`
- `old-macdonald-cow`, `-pig`, `-duck`, `-sheep`, `-horse`

Each day picks the next one in a fixed shuffled order. Repeats look a little different, because the clouds, flowers and camera moves change with the date. More rhymes are added in `beebaaboo/rhymes.py`, and their scenes in `beebaaboo/scenes.py`.

## Try it on a computer
```
pip install -r requirements.txt
bash scripts/fetch_models.sh
python -m beebaaboo.daily --rhyme twinkle --no-send
```
This needs `ffmpeg` and the Comfortaa font installed (`apt install ffmpeg fonts-comfortaa` on Ubuntu). The video and a picture of each scene land in the `out` folder.

## Good to know
- The voice is computer speech turned into singing, so it sounds a little robotic, and small words like "a" can blur.
- Every picture is drawn by the code itself, so nothing needs an account or a key. The characters bounce, sway, blink and wave, and the singer's mouth opens on each sung note. It's simple cartoon animation, not film-quality.
- On YouTube, mark each video **Made for kids**.
