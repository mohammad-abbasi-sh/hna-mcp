# hna-mcp 📰

mcp-name: io.github.mohammad-abbasi-sh/hna-mcp

سرور MCP **فقط‌خواندنی** و غیررسمی برای **[hna.de](https://www.hna.de)** (HNA، روزنامهٔ «هسیشه/نیدرزکزیشه آلگماینه») — روزنامهٔ منطقه‌ای کاسل (گروه ایپن)، تأسیس ۱۹۴۵، تیراژ چاپ روزانه حدود ۱۶۰ هزار نسخه، بزرگ‌ترین پورتال خبری منطقهٔ خودش — از طریق فیدهای رسمی RSS (بدون کلید، بدون ورود) و صفحات مقالات که متن کامل آن‌ها از پاراگراف‌های `<article>` رندرشده در سرور می‌آید. تازه‌ترین خبرها، خبرها بر اساس بخش، جست‌وجوی کلیدواژه، خبرها بر اساس نویسنده، فهرست بخش‌ها و متن کامل مقالات. بدون کلید، بدون ورود.

> ساختهٔ محمد عباسی، بخشی از «کارخانهٔ MCP آلمان». وابسته به hna.de نیست.

## برای ایجنت‌های هوش مصنوعی

به پیکربندی کلاینت MCP اضافه کنید (stdio):

```json
{
  "mcpServers": {
    "hna": {
      "command": "uvx",
      "args": ["hna-mcp==0.1.0"]
    }
  }
}
```

یا به‌صورت محلی اجرا کنید: `python -m hna_mcp.server` (نیازمند `mcp<2` و `httpx`).

## ابزارها

| ابزار | توضیح |
|------|-------------|
| `hna_latest` | تازه‌ترین خبرهای hna.de (فید اصلی RSS، ۴۰ مورد)، جدیدترین اول — `limit` بین ۱ تا ۴۰. هر مورد عنوان، لینک مقاله، خلاصه، بخش (از مسیر لینک)، نویسنده (dc:creator — در حدود نیمی از موارد خالی)، آدرس تصویر (media:thumbnail، ۱۲۰۰×۶۷۵) و زمان انتشار دارد |
| `hna_by_section` | تازه‌ترین خبرهای hna.de از یک بخش (فید RSS همان بخش، ۴۰ مورد) — `section`: `politik`، `sport`، `kassel`، `lokales`، `welt`، `wirtschaft`، `kultur`، `verbraucher` یا `wissen`؛ `limit` بین ۱ تا ۴۰. بایرن، آلمان و پانوراما بخش نیستند (فید آن‌ها HTTP 200 می‌دهد ولی عین فید اصلی است) |
| `hna_search_news` | جست‌وجوی خبرهای hna.de با کلیدواژه (عنوان + خلاصه + بخش + نویسنده) در فید اصلی و نه فید بخش — `query` (مثلاً «Kassel» یا «Weihnachten»)، `limit` بین ۱ تا ۴۰. جدیدترین اول، بدون تکرار لینک |
| `hna_by_author` | تازه‌ترین خبرهای hna.de از یک نویسنده (فیلد dc:creator فیدها) در فید اصلی و بخش‌ها — `author` (مثلاً «Dieter Sell»، تطابق زیررشته‌ای، بدون حساسیت به بزرگی و کوچکی حروف)، `limit` بین ۱ تا ۴۰. حدود نیمی از موارد فید نویسنده ندارند و هرگز تطابق نمی‌یابند |
| `hna_sections` | بخش‌های hna.de با آدرس فیدهای رسمی RSS آن‌ها — politik, sport, kassel, lokales, welt, wirtschaft, kultur, verbraucher, wissen |
| `hna_get_article` | متن کامل یک صفحهٔ مقالهٔ hna.de (پاراگراف‌های `<article>` رندرشده در سرور) — `url`: آدرس مقالهٔ hna.de (‎/welt/<slug>-zr-<id>.html). عنوان، زمان انتشار، نویسنده (در خبرهای خبرگزاری بدون بایلاین خالی است)، بخش، متن و تعداد واژه‌ها را برمی‌گرداند. صفحهٔ پولی، در صورت وجود، فقط `paywalled: true` با خلاصه را برمی‌گرداند (یا نمونهٔ رایگان، اگر صفحه نمونه داشته باشد). آدرس‌های فید، صفحهٔ اصلی و لینک‌های خارجی رد می‌شوند |
| `hna_health` | بررسی دسترسی (ok / blocked / error) — یک درخواست مؤدبانه |

خروجی نمونه (`hna_latest` با `limit` برابر ۱):

```json
{"feed_title": "HNA - Startseite", "total_results": 40, "count": 1,
 "items": [
  {"title": "Wie elektrische Christbaumkerzen die Welt eroberten",
   "link": "https://www.hna.de/welt/wie-elektrische-christbaumkerzen-die-welt-eroberten-zr-94626265.html",
   "description": "Kein Rauch, kein Geruch, keine Brandgefahr: Vor 125 Jahren begann in einer kleinen US-Stadt eine weihnachtliche Revolution: Elektrische Christbaumkerzen kamen auf den Markt. Und waren anfangs ein teurer Luxus.",
   "published": "2026-12-07T10:19:16+00:00",
   "section": "welt", "author": "Dieter Sell",
   "image_url": "https://www.hna.de/assets/images/45/149/45149579-geschmueckter-weihnachtsbaum-mit-elektrischen-lichtern-vorn-in-der-mitte-des-bildes-ist-eine-rote-christbaumkugel-zu-sehen-im-hintergrund-unscharf-2shA1qMwlIef.jpg"},
  ...]}
```

نکته‌ها:
- سرور فیدهای رسمی **RSS** را می‌خواند — فید اصلی `https://www.hna.de/rssfeed.rdf` (۴۰ مورد، عنوان کانال «HNA - Startseite»، بررسی زنده در ۷ دسامبر ۲۰۲۶) و نه فید بخش `https://www.hna.de/<section>/rssfeed.rdf` (هر کدام ۴۰ مورد: politik, sport, kassel, lokales, welt, wirtschaft, kultur, verbraucher, wissen — همه بررسی زنده در ۷ دسامبر ۲۰۲۶؛ فیدهای بخش موارد متفاوتی دارند، فید اصلی فقط در ۶ مورد از ۴۰ مورد با سیاست، در ۵ مورد با ورزش، در ۵ مورد با محلی و در ۰ مورد با کاسل هم‌پوشانی دارد).
- **سه فید عین فید اصلی‌اند و بخش نیستند:** ‎/bayern/rssfeed.rdf‎، ‎/deutschland/rssfeed.rdf‎ و ‎/panorama/rssfeed.rdf‎ هر کدام ۴۰ از ۴۰ مورد با فید اصلی هم‌پوشانی دارند (عنوان کانال فید پانوراما حتی «HNA - Startseite» است). `hna_by_section` آن‌ها را رد می‌کند، مثل فید خالی آب‌وهوای tz.de.
- **موارد فید نویسنده و تصویر دارند، ولی دسته‌بندی ندارند** — بخش از مسیر لینک به دست می‌آید (‎/politik/‎، ‎/kassel/‎ و …). ۲۰ مورد از ۴۰ مورد فید اصلی نویسندهٔ `dc:creator` دارند؛ هر ۴۰ مورد تصویر `media:thumbnail` (۱۲۰۰×۶۷۵) دارند. هر ۴۰ لینک نمونه‌برداری‌شدهٔ فید در hna.de هستند — لینک خارجی دیده نشد، ولی محافظ باقی می‌ماند. بخش‌های مسیر لینک فید اصلی `leute` و `leben` را هم شامل می‌شود که فید بخش جداگانه ندارند.
- **متن مقاله، صادقانه:** صفحات hna.de **یک بلوک JSON-LD از نوع WebPage دارند که mainEntity آن یک NewsArticle است** (headline، description، datePublished، author، isAccessibleForFree — بدون articleBody) — متن از پاراگراف‌های `<article>` خوانده می‌شود. پاراگراف‌های اضافی حذف می‌شوند: بایلاین «Von: …» / «Von …» (به‌عنوان نویسنده نگه داشته می‌شود — «Von: Dieter Sell» در بالای یک صفحه؛ نمونهٔ فرهنگ اصلاً بایلاین ندارد و JSON-LD آن هم نویسنده ندارد)، قطعهٔ جاوااسکریپت دکمهٔ اشتراک‌گذاری «KommentareDruckenTeilen…» — که در hna **با اولین `<p>` همراه با زیرنویس تصویر و لید ترکیب شده است، پس کل پاراگراف حذف می‌شود** — و پاراگراف‌های تبلیغاتی («Ihr Qualitäts-Ticket der …»، «Unser Newsletter versorgt Sie jeden Abend …»). خلاصه به‌جای پاراگراف لید، از description در JSON-LD می‌آید. اعتبار همکاری («Dieser Artikel entstand in einer Content-Partnerschaft mit …») متن واقعی مقاله است و نگه داشته می‌شود. نمونه‌ها: مقالهٔ جهان با ۱۳ پاراگراف / ۶۴۵ واژه، مقالهٔ فرهنگ با ۶ پاراگراف / ۵۰۹ واژه.
- **تاریخ از datePublished در JSON-LD می‌آید** و در صورت نبود، از تگ `<time datetime="…Z">` (ISO، UTC) — صفحات hna خط تاریخ «Stand:» ندارند.
- **پی‌وال (دفاعی، تأییدنشده):** نه نشانگر «HNA+» و نه پرچم dataLayer با نام `isPaywallContent` در هیچ‌یک از دو مقالهٔ نمونه دیده نشد؛ هر دو `isAccessibleForFree=true` هستند — هیچ مقالهٔ پولی برای نمونه‌برداری یافت نشد. شاخهٔ پی‌وال (نشانگر یا `isAccessibleForFree=false` + متن خالی ← `paywalled: true` + خلاصه؛ صفحهٔ نشانه‌دار که هنوز متن دارد، آن متن را به‌عنوان نمونهٔ رایگان برمی‌گرداند) پیاده شده و با فیکسچرهای مصنوعی تست شده است؛ صفحه‌ای بدون متن قابل‌استفاده و بدون نشانگر پی‌وال خطا می‌دهد، هرگز ادعای پی‌وال ساختگی نمی‌سازد.
- **صفحهٔ ویدیویی نیست:** در هیچ فیدی لینک ویدیو یافت نشد (هر ۴۰ لینک فید اصلی به `.html` ختم می‌شوند) — شاخهٔ ویدیو وجود ندارد.
- **یادداشت نام:** `hna-mcp` در PyPI و npm آزاد است (هر دو ۴۰۴) و رجیستری رسمی MCP هیچ سروری برای hna.de فهرست نمی‌کند — مسیری کاملاً آزاد.
- داده‌ها: فیدهای عمومی RSS و صفحات مقالات hna.de — بدون کلید، بدون ورود، فقط‌خواندنی.

## توسعه

```bash
python3 -m venv .venv && .venv/bin/pip install "mcp<2" httpx pytest
.venv/bin/pip install -e .
.venv/bin/python -m pytest tests/ -q
```

- `tests/test_domain.py` — آفلاین، فیدهای واقعی ضبط‌شده (فید اصلی ۴۰ مورد، سیاست ۴۰ مورد) به‌علاوهٔ دو صفحهٔ مقالهٔ واقعی (جهان، فرهنگ) و فیکسچرهای مصنوعی پی‌وال را تجزیه می‌کند
- `tests/test_live.py` — درخواست‌های زندهٔ محتاطانه به hna.de

تست‌ها: ۳۷ از ۳۷ سبز (۲۸ آفلاین + ۹ زنده، ۷ دسامبر ۲۰۲۶).

## مجوز

[PolyForm Noncommercial 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0/) — رایگان برای استفادهٔ شخصی و غیرتجاری؛ استفادهٔ تجاری به مجوز جداگانه نیاز دارد (به LICENSE مراجعه کنید).

---

Built by [Mohammad Abbasi](https://github.com/mohammad-abbasi-sh) — [Almanibama](https://almanibama.ir) · [mabbasi.ir](https://mabbasi.ir)
