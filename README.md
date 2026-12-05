# AI Bug Fixer & Tutor

Code paste korle bug khuje dey, fix suggest kore, ar Bengali + English-e bujhiye dey.
(Code paste করলে bug খুঁজে দেয়, fix suggest করে, আর বাংলা + English-এ বুঝিয়ে দেয়।)

---

## Screenshots

| Dashboard | Bug Report |
|---|---|
| ![Dashboard](docs/screenshots/dashboard.png) | ![Bug Report](docs/screenshots/bug-report.png) |

| Fixed Code | AI Tutor |
|---|---|
| ![Fixed Code](docs/screenshots/fixed-code.png) | ![AI Tutor](docs/screenshots/ai-tutor.png) |

---

## ১. কীভাবে চালাবেন (Windows)

1. **Python 3.10+** install করা থাকতে হবে।
2. `scripts/1_setup_windows.bat` **double-click** করুন (শুধু প্রথমবার)।
3. `backend/.env` ফাইল খুলে নিজের **Groq API key** বসান
   (free key: https://console.groq.com/keys)।
4. `scripts/2_start_backend_windows.bat` double-click → backend চালু হবে (port 5000)।
5. `scripts/3_start_frontend_windows.bat` double-click → browser-এ website খুলবে (port 5500)।

Mac / Linux-এ একই কাজ করুন `scripts/*_mac_linux.sh` দিয়ে।

> Frontend অবশ্যই `http://127.0.0.1:5500` বা `http://localhost:5500`-এ চালাতে হবে
> (VS Code Live Server-ও চলবে)। না হলে CORS error আসবে।
> Port বদলাতে চাইলে `backend/config.py`-এর `ALLOWED_ORIGINS` বদলান।

AI ছাড়াও **Find Bugs** আর **Generate Fix** কাজ করে। শুধু **AI Fix Code** আর
**AI Explain**-এর জন্য Groq key লাগে।

---

## ২. ফোল্ডার structure (কোন ফাইলে কী আছে)

```
AI-Bug-Fixer-Tutor/
├── README.md                 <- এই ফাইল
├── .gitignore                <- .env, venv git-এ যাবে না
├── scripts/                  <- double-click করে চালানোর ফাইল
├── docs/screenshots/         <- README-র ছবি
│
├── backend/                  <- Python (Flask) server
│   ├── app.py                <- server শুরু হয় এখান থেকে
│   ├── config.py             <- সব setting (port, limit, AI model)
│   ├── requirements.txt      <- দরকারি package list
│   ├── .env.example          <- .env-এর নমুনা (এটা copy করে .env বানান)
│   ├── routes/               <- URL গুলো (API endpoint)
│   │   ├── home_routes.py        GET  /
│   │   ├── analyze_routes.py     POST /analyze, /fix
│   │   ├── ai_routes.py          POST /ai-explain, /ai-fix
│   │   └── run_routes.py         POST /run (default-এ বন্ধ)
│   ├── services/             <- আসল কাজের logic
│   │   ├── bug_scanner.py        সব scan একত্র করে report বানায়
│   │   ├── python_scanner.py     Python code check
│   │   ├── generic_scanner.py    JS/Java/C/HTML/CSS check
│   │   ├── issue_builder.py      একটা issue-র format
│   │   ├── auto_fixer.py         নিরাপদ auto fix (AI ছাড়া)
│   │   ├── ai_tutor.py           Groq AI (explain + fix)
│   │   └── code_runner.py        Python code চালানো
│   ├── utils/validation.py   <- input যাচাই
│   └── tests/                <- automatic test
│
└── frontend/                 <- Website (HTML/CSS/JS)
    ├── index.html            <- একমাত্র page
    ├── css/                  <- design, ভাগ করা
    │   ├── base.css              রং, font, মূল style
    │   ├── navbar.css            উপরের menu
    │   ├── layout.css            page layout, panel
    │   ├── forms-editor.css      dropdown, code box
    │   ├── buttons.css           button
    │   ├── stats-progress.css    stat card, progress bar
    │   ├── bug-report.css        issue card, AI Tutor
    │   ├── history-compare.css   history, compare, footer, toast
    │   ├── responsive.css        mobile/tablet
    │   └── utilities.css         ছোটখাটো helper
    └── js/                   <- কাজ, ভাগ করা (এই ক্রমে load হয়)
        ├── config.js             API address, limit
        ├── state.js              চলতে থাকা data
        ├── utils.js              copy, download, toast ইত্যাদি
        ├── ui.js                 button/progress/counter update
        ├── api.js                backend-কে request পাঠানো
        ├── tutor-display.js      বাংলা/English explanation দেখানো
        ├── report.js             bug report দেখানো
        ├── history.js            history (browser-এ save)
        ├── actions.js            Find Bugs / Fix / AI Fix / AI Explain
        ├── events.js             button click গুলো জোড়া
        └── main.js               শুরু (সবার শেষে)
```

---

## ৩. Test চালানো

```
cd backend
venv\Scripts\activate          (Mac/Linux: source venv/bin/activate)
python -m unittest discover -s tests -t .
```

---

## ৪. নিরাপত্তা

- `backend/.env`-এ আপনার **গোপন API key** থাকে। এটা কাউকে পাঠাবেন না, GitHub-এ দেবেন না
  (`.gitignore` এটা আটকায়)।
- `/run` endpoint নিজের computer-এ code চালায়, তাই default-এ **বন্ধ**।
  Website এটা ব্যবহার করে না। দরকার হলে `.env`-এ `ENABLE_CODE_RUNNER=true` দিন।

---

## ৫. নতুন কিছু যোগ করতে চাইলে

| কাজ | কোন ফাইল |
|---|---|
| নতুন bug rule (Python) | `backend/services/python_scanner.py` |
| নতুন bug rule (JS/Java...) | `backend/services/generic_scanner.py` |
| নতুন auto fix | `backend/services/auto_fixer.py` |
| AI-র prompt বদলানো | `backend/services/ai_tutor.py` |
| AI model বদলানো | `backend/.env` -> `GROQ_MODEL` |
| নতুন API URL | `backend/routes/` + `backend/app.py`-তে register |
| রং বদলানো | `frontend/css/base.css` |
| নতুন button-এর কাজ | `frontend/js/actions.js` + `frontend/js/events.js` |
