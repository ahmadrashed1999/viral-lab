<div align="center">

# 🎬 Viral Lab

**استوديو فيديوهات قصيرة كامل داخل Claude، والعربية فيه أولًا**

An Arabic-first short video studio that runs inside Claude

[**⬇️ تنزيل**](../../releases/latest) · [**🌐 الموقع والأمثلة**](https://ahmadalbarghash.tech/vskill/) · [**⭐ نسخة Pro**](https://ahmadalbarghash.tech/vskill/#pricing) · [**🇬🇧 English**](#english)

<img src="docs/preview.gif" alt="ستة أمثلة متحركة: كوميكس، إعلان منتج، محادثة، سبورة، كلمات متحركة، سباق أعمدة" width="100%">

</div>

<div dir="rtl">

## ما هو؟

تعطيه فكرة وستايل، فيعطيك فيديو جاهزًا للنشر على TikTok وReels وShorts وYouTube. يختار المنصة، ويبحث عن المعلومات ومصادرها، ويقيّم عشر افتتاحيات، ويكتب السكربت، ويرسم المشاهد، ويضيف الصوت، ثم يراجع النتيجة قبل تسليمها.

الأنماط يرسمها الكود على جهازك، فلا تحتاج إلى مولّد صور أو فيديو.

هذه نسخة **Basic** المجانية، وفيها 8 أنماط كاملة. نسخة [Pro](https://ahmadalbarghash.tech/vskill/#pricing) تضيف 14 نمطًا آخر.

> لا توجد أداة تضمن المشاهدات. ما يفعله Viral Lab هو أن يعطيك افتتاحية مدروسة، وإيقاعًا سريعًا، ومعلومة موثّقة، وطريقة تتعلم بها من أرقام صفحتك.

## ماذا يفعل؟

- **💡 أفكار:** بنك أفكار مقيّم لأي مجال، مع تقويم نشر لثلاثين يومًا.
- **🪝 افتتاحيات وسكربت:** عشر افتتاحيات بعلامات، وسؤال يحرّك التعليقات، ونهاية تعيد المشاهدة.
- **🎨 8 أنماط بصرية:** إعلانات، وكوميكس، ومحادثات، وسبورة، وأرقام متحركة.
- **🛍️ إعلان من صورة واحدة:** صورة المنتج وسعره ومميزاته تصبح إعلانًا.
- **🔎 التعلم من مرجع:** أعطه فيديو أو صورة يعجبك أسلوبها، فيقيس الألوان والإيقاع ويطبّقها على فكرتك.
- **🏪 حزم للمحلات:** مطاعم، وعيادات، وعقارات، ومتاجر. في كل حزمة 30 فكرة.
- **🖥️ لوحة تحكم:** الأفكار والمشاريع والهوية وأرقام صفحاتك في مكان واحد.

## الأنماط

<img src="docs/styles.jpg" alt="لقطة من كل نمط مع اسمه" width="100%">

| النمط | الاسم في الأوامر | يناسب |
|---|---|---|
| كوميكس | `comics` | المقارنات وتصحيح الخرافات |
| إعلان منتج | `product` | المحلات والعروض |
| محادثة | `chat` | الحوارات الطريفة وأسئلة الزبائن |
| سباق أعمدة | `race` | الترتيب عبر السنين |
| كلمات متحركة | `kinetic` | الاقتباسات وعلم النفس |
| موشن | `motion` | الأرقام والقوائم |
| سبورة | `whiteboard` | شرح «كيف» و«لماذا» |
| إنفوجرافيك | `infographic` | الإحصاءات |

## نسخة Pro

<img src="docs/pro.jpg" alt="لقطات من اثني عشر نمطًا في نسخة Pro" width="100%">

| | Basic (هذا المستودع) | Pro |
|---|:---:|:---:|
| السعر | مجانًا | [اطلبها من الموقع](https://ahmadalbarghash.tech/vskill/#pricing) |
| الأنماط البصرية | 8 | 22 |
| بنك الأفكار والافتتاحيات والسكربت | ✅ | ✅ |
| حزم المحلات ولوحة التحكم | ✅ | ✅ |
| التعلم من فيديو أو صورة مرجعية | ✅ | ✅ |
| مونتاج صوتك أو فيديوك بـ18 شكلًا | | ✅ |
| غُرزة، والمخطوطات، والجدارية الحية، والزخرفة | | ✅ |
| بكسل، وثري دي، وخرائط، وورق مقصوص | | ✅ |
| خبر عاجل، وقصص أطفال | | ✅ |
| تجميع مقاطع الذكاء الاصطناعي وباقات النيش | | ✅ |

### [⭐ شاهد أمثلة Pro واطلبها من الموقع](https://ahmadalbarghash.tech/vskill/#pricing)

## التنزيل والتثبيت

### الطريقة 1: تطبيق Claude أو claude.ai (الأسهل)

1. نزّل ملف **`viral-lab-basic.zip`** من [صفحة الإصدارات](../../releases/latest)، ولا تفك ضغطه.
2. من **Settings ثم Capabilities** تأكد أن **Code execution and file creation** مفعّل.
3. افتح **Plugins** من القائمة الجانبية، واضغط **Add** ثم **Upload plugin**، واختر الملف.
4. افتح محادثة جديدة واكتب طلبك.

إذا ظهر عندك **Customize** بدل **Plugins**، فالطريق هو: **Customize ثم Skills ثم + ثم Create skill ثم Upload a skill**.

### الطريقة 2: Claude Code بأمرين

</div>

```
/plugin marketplace add ahmadrashed1999/viral-lab
/plugin install viral-lab-basic@viral-lab
```

<div dir="rtl">

### الطريقة 3: نسخ المجلد يدويًا

Windows (PowerShell):

</div>

```powershell
git clone https://github.com/ahmadrashed1999/viral-lab.git
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse viral-lab\skills\viral-lab-basic "$HOME\.claude\skills\viral-lab-basic"
```

<div dir="rtl">

macOS وLinux:

</div>

```bash
git clone https://github.com/ahmadrashed1999/viral-lab.git
mkdir -p ~/.claude/skills
cp -r viral-lab/skills/viral-lab-basic ~/.claude/skills/
```

<div dir="rtl">

## المتطلبات للتشغيل على جهازك

- Python 3.10 أو أحدث
- [ffmpeg](https://ffmpeg.org/download.html)

ثبّت المكتبات، ثم افحص جهازك من داخل مجلد `skills/viral-lab-basic`:

</div>

```
pip install numpy pillow opencv-python-headless pycairo
python lab.py doctor
```

<div dir="rtl">

يخبرك `doctor` بما ينقص وكيف تصلحه. على macOS وLinux اكتب `python3` بدل `python`.

## جرّبه الآن

اكتب لـ Claude بكلامك العادي:

- «بدي 3 فيديوهات عن التاريخ الإسلامي»
- «اعمل إعلان لهالكرسي، السعر 149 دينار» مع صورة المنتج
- «اعمل فيديو كوميكس: القهوة ضد الشاي»

أو من سطر الأوامر:

</div>

```
python lab.py ideas "تاريخ إسلامي"
python lab.py make coffee --idea "القهوة ضد الشاي" --style comics
python lab.py check coffee
python lab.py render coffee
python lab.py panel
```

<div dir="rtl">

بعد `make` يملأ Claude خطة الفيديو. ولا يبدأ `render` قبل أن تكتمل الخطة.

## لوحة التحكم

<img src="docs/panel.jpg" alt="صفحة الأفكار في لوحة التحكم" width="100%">

## الرخصة

استخدم السكل لنفسك أو لنشاطك التجاري، والفيديوهات التي تصنعها لك. يمكنك مشاركة الملف كما هو، ولا يُسمح ببيعه أو نشر نسخة معدّلة منه. التفاصيل في [LICENSE.md](LICENSE.md)، ورخص الخطوط والأصوات والمكتبات في [LICENSES.md](skills/viral-lab-basic/LICENSES.md).

</div>

---

## English

**Viral Lab** turns an idea and a style into a finished vertical video. It picks the platform, researches the facts, scores ten hooks, writes the script, draws the scenes, adds sound and reviews the result. It works Arabic first and also takes requests in English.

The styles are drawn by code on your own machine, with no image or video generator. No tool can guarantee views, and this one doesn't claim to.

This is the free **Basic** edition: 8 complete styles, an idea bank with a 30-day calendar, hooks and scripts, product ads from one photo, style matching from a reference, four trade packs and a control panel.

**[⭐ Get Pro from the website](https://ahmadalbarghash.tech/vskill/#pricing)** for all 22 styles (living fresco, stitch, manuscripts, pixel, 3D, maps, paper, kids and more), editing your own voice or video in 18 looks, AI clip assembly and niche packs.

### Install

**Claude app or claude.ai:** download `viral-lab-basic.zip` from [Releases](../../releases/latest) and keep it zipped. Turn on **Code execution and file creation** in **Settings → Capabilities**. Then open **Plugins → Add → Upload plugin** and choose the file. If your sidebar shows **Customize** instead, go to **Customize → Skills → + → Create skill → Upload a skill**.

**Claude Code:**

```
/plugin marketplace add ahmadrashed1999/viral-lab
/plugin install viral-lab-basic@viral-lab
```

**By hand:** copy `skills/viral-lab-basic` into `~/.claude/skills/`.

**To render on your machine:** Python 3.10+ and ffmpeg.

```
pip install numpy pillow opencv-python-headless pycairo
python lab.py doctor
```

### Try it

- "Make 3 TikToks about the human body"
- "Make an ad for this chair, price 149" with a photo

### Licence

Free to use for yourself or your business, and the videos are yours. You can share the file unchanged. Selling it or publishing a modified version is not allowed. See [LICENSE.md](LICENSE.md).
