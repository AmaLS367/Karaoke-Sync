# 🎤 Karaoke Sync

Берём песню, берём `.lrc` с таймкодами и получаем караоке прямо в терминале или отдельном окне.  
Не продакшн, не pet-project, а просто идея, которая показалась забавной.

A minimal karaoke toy: feed it a song and an `.lrc` file and you get synced lyrics either in the terminal or in a styled window.  
Not meant for production, not a polished product — just something fun to hack on.

---

## 🚀 Как запустить / How to run

```bash
git clone https://github.com/yourname/karaoke.git
cd karaoke
pip install -r requirements.txt
python -m app.main
````

Файлы `.mp3` и `.lrc` кладутся в папку `assets/` (пути задаются в `config.py`).
Put your `.mp3` and `.lrc` files into `assets/` (filenames configurable in `config.py`).

---

🙃 Зачем это всё? / Why?

Просто так. Иногда хочется сделать бессмысленную, но весёлую штуку — вот это оно.
Sometimes you just want to build something pointless yet fun — that’s it.

## 📝 License

MIT — можно использовать и менять как угодно.
