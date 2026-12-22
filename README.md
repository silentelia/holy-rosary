# Holy Rosary — المسبحة الوردية

A desktop app for the Holy Rosary and the Divine Mercy Chaplet on Linux, in Arabic and English.
تطبيق سطح مكتب للمسبحة الوردية ومسبحة الرحمة الإلهية على لينكس، بالعربية والإنجليزية.

---

## English

### Why this app exists

I made this app because I found that there is no rosary app for Linux. There are good ones for
phones, but on a Linux desktop there was nothing I could use, so I built this one.

### Screenshots

![The home screen of the Holy Rosary app in English](screenshots/home-english.png)

The home screen: the mysteries of the day, and the Rosary or the Divine Mercy Chaplet one click away.

### Who wrote it

I did not write the code myself. I built this app with the help of an AI agent called **Instinct**,
which wrote the code, the tests and the packaging under my direction, while I reviewed the prayers,
the order of the beads and everything the app says.

### Built with Python

The app is written in Python, using Qt through PySide6 (it also runs on PyQt5). It is packaged as a
Debian `.deb` for Ubuntu and other Debian-based distributions.

### Open source

This app is open source under the **GNU General Public License v3 (GPL-3)**. See [LICENSE](LICENSE).
Anyone who wants to develop it further is welcome to do so: fork it, change it, translate it, send
improvements. You do not need to ask me first.

### Languages

The app contains two languages: **English** and **Arabic**.

I did not add other languages because I am not confident about the accuracy of the sources available
online for them, and because I do not know those languages well enough to check those sources myself.
A prayer app that says the wrong words is worse than no app at all.

If you want to add a language, you are very welcome to. The only condition is that you review the
prayers in that language carefully before you add them.

### Sources I reviewed

- The **English** version of the prayers was reviewed against **https://prayrosary.net/**.
- The **Arabic** version of the prayers was reviewed against **https://rosary-ar.org/**.

The app's own screens, buttons and headings are not prayers and are worded by the app itself.

### Images

All the images used in the app are free to use. The paintings on the mystery pages are
public-domain works by old masters; the painting, artist, date and collection of each one are listed
in [CREDITS.md](CREDITS.md).

### A request

If you use this app, please pray for me. And thank you to everyone who does.

---

## العربية

### لماذا وُجد هذا التطبيق

عملت هذا التطبيق لأنني اكتشفت أنه لا يوجد تطبيق للمسبحة الوردية على لينكس. توجد تطبيقات جيدة
للهواتف، لكن على سطح مكتب لينكس لم أجد شيئًا أستطيع استخدامه، فعملت هذا التطبيق.

### صور من البرنامج

![الشاشة الرئيسية لتطبيق المسبحة الوردية بالعربية](screenshots/home-arabic.png)

الشاشة الرئيسية: أسرار اليوم، ومنها تبدأ المسبحة الوردية أو مسبحة الرحمة الإلهية.

### من كتبه

أنا لم أكتب هذا التطبيق بنفسي، بل استعنت بوكيل الذكاء الاصطناعي **Instinct**، وهو الذي كتب الكود
والاختبارات وحزمة التثبيت تحت إشرافي، أما أنا فراجعت الصلوات وترتيب الحبات وكل ما يقوله التطبيق.

### مكتوب بلغة بايثون

التطبيق مكتوب بلغة بايثون، ويستخدم Qt عن طريق PySide6 (ويعمل أيضًا على PyQt5)، ومُحزَّم كملف
`.deb` لأوبونتو والتوزيعات المبنية على دبيان.

### مفتوح المصدر

هذا التطبيق مفتوح المصدر تحت رخصة **GPL-3** (رخصة جنو العمومية الإصدار الثالث). انظر
[LICENSE](LICENSE). وكل من يريد تطويره فهو مرحب به: انسخه وعدّله وترجمه وأرسل تحسيناتك، ولا حاجة
أن تسألني أولًا.

### اللغات

التطبيق يحتوي على لغتين: **الإنجليزية** و**العربية**.

لم أضف لغات أخرى لعدم ثقتي في دقة المصادر المتاحة على الإنترنت لهذه اللغات، ولأنني لا أعرف تلك
اللغات جيدًا حتى أراجع وراء المصادر بنفسي. وتطبيق صلاة يقول كلامًا خطأ أسوأ من ألا يوجد تطبيق.

وإذا أردت أن تضيف لغة جديدة فأنت مرحب بك، والمهم فقط أن تراجع صلوات هذه اللغة جيدًا قبل أن تضيفها.

### المصادر التي راجعت عليها

- النسخة **الإنجليزية** من الصلوات راجعتها على **https://prayrosary.net/**.
- النسخة **العربية** من الصلوات راجعتها على **https://rosary-ar.org/**.

أما شاشات التطبيق وأزراره وعناوينه فهي ليست صلوات، وهي من صياغة التطبيق نفسه.

### الصور

جميع الصور المستخدمة في التطبيق حرة الاستخدام. ولوحات صفحات الأسرار لوحات فنية قديمة من الملك
العام، واسم كل لوحة وراسمها وتاريخها ومكان حفظها مذكورة في [CREDITS.md](CREDITS.md).

### رجاء

إن استخدمت هذا التطبيق فصلِّ لأجلي. وشكرًا لكل من يفعل.

---

## Install — التثبيت

```sh
sudo apt install ./rosary-app_3.51_all.deb
```

It is also on the Snap Store: `sudo snap install rosary-app` — https://snapcraft.io/rosary-app

Installing a newer `.deb` upgrades the old version in place. To remove it:

```sh
sudo apt remove rosary-app
```

تثبيت نسخة أحدث يستبدل القديمة في مكانها. وللإزالة استخدم الأمر أعلاه.

وهو متاح أيضًا على Snap Store: `sudo snap install rosary-app` — https://snapcraft.io/rosary-app

## Run from source — التشغيل من المصدر

```sh
pip install -r requirements.txt
python3 -m rosary_app.main
```

## Build the .deb — بناء الحزمة

```sh
./build_deb.sh      # writes /downloads/rosary-app_<version>_all.deb
```

## Tests — الاختبارات

```sh
QT_QPA_PLATFORM=offscreen python3 -m unittest discover -s tests -v
```

## Adding a language — إضافة لغة

Add an entry to `rosary_app/i18n.json` with the same keys as `en`, and add it to `LANGS` in
`rosary_app/main.py`. Then run the tests and read every prayer on every page in that language
before you open a pull request.

أضف مدخلًا في `rosary_app/i18n.json` بنفس مفاتيح `en`، وأضفه إلى `LANGS` في `rosary_app/main.py`،
ثم شغّل الاختبارات واقرأ كل صلاة في كل صفحة بهذه اللغة قبل أن ترسل التعديل.

## Licence — الرخصة

Code: **GPL-3.0-or-later**, see [LICENSE](LICENSE).
The paintings are public-domain works, and the prayer texts are the prayers of the Church; neither is
covered by the code licence. See [CREDITS.md](CREDITS.md) and [docs/copyright](docs/copyright).

الكود: **GPL-3.0-or-later**، انظر [LICENSE](LICENSE).
اللوحات أعمال فنية من الملك العام، ونصوص الصلوات هي صلوات الكنيسة، ولا يغطيها ترخيص الكود.
انظر [CREDITS.md](CREDITS.md) و[docs/copyright](docs/copyright).

## Developer — المطوّر

Silent Elia

For questions, corrections, or anything about the app, open an issue in this repository:
https://github.com/silentelia/holy-rosary/issues

للأسئلة أو التصحيحات أو أي أمر يخص التطبيق، افتح مسألة (issue) في هذا المستودع:
https://github.com/silentelia/holy-rosary/issues
