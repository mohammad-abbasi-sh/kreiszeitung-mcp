# kreiszeitung-mcp 📰

mcp-name: io.github.mohammad-abbasi-sh/kreiszeitung-mcp

سرور MCP **فقط‌خواندنی** و غیررسمی برای **[kreiszeitung.de](https://www.kreiszeitung.de)** (کرایس‌تسایتونگ، زیکه) — روزنامهٔ منطقه‌ای گروه ایپن برای ناحیهٔ دیپهولتس و منطقهٔ برمن — از طریق فیدهای رسمی RSS (بدون کلید، بدون ورود) و صفحات مقالات که متن کامل آن‌ها از پاراگراف‌های `<article>` رندرشده در سرور می‌آید. تازه‌ترین خبرها، خبرها بر اساس بخش، جست‌وجوی کلیدواژه، خبرها بر اساس نویسنده، فهرست بخش‌ها و متن کامل مقالات. بدون کلید، بدون ورود.

> ساختهٔ محمد عباسی، بخشی از «کارخانهٔ MCP آلمان». وابسته به kreiszeitung.de نیست.

## برای ایجنت‌های هوش مصنوعی

به پیکربندی کلاینت MCP اضافه کنید (stdio):

```json
{
  "mcpServers": {
    "kreiszeitung": {
      "command": "uvx",
      "args": ["kreiszeitung-mcp==0.1.0"]
    }
  }
}
```

یا به‌صورت محلی اجرا کنید: `python -m kreiszeitung_mcp.server` (نیازمند `mcp<2` و `httpx`).

## ابزارها

| ابزار | توضیح |
|------|-------------|
| `kreiszeitung_latest` | تازه‌ترین خبرهای kreiszeitung.de (فید اصلی RSS، ۴۰ مورد)، جدیدترین اول — `limit` بین ۱ تا ۴۰. هر مورد عنوان، لینک مقاله، خلاصه، بخش (از مسیر لینک)، نویسنده (dc:creator — در حدود دو سوم موارد خالی)، آدرس تصویر (media:thumbnail، ۱۲۰۰×۶۷۵) و زمان انتشار دارد |
| `kreiszeitung_by_section` | تازه‌ترین خبرهای kreiszeitung.de از یک بخش (فید RSS همان بخش، ۴۰ مورد — فرهنگ فقط ۱۸ مورد) — `section`: `politik`، `sport`، `lokales`، `deutschland`، `welt`، `wirtschaft`، `kultur`، `verbraucher`، `wissen`، `boulevard` یا `leben`؛ `limit` بین ۱ تا ۴۰. بایرن، پانوراما و نظر بخش نیستند (فید آن‌ها HTTP 200 می‌دهد ولی عین فید اصلی است) |
| `kreiszeitung_search_news` | جست‌وجوی خبرهای kreiszeitung.de با کلیدواژه (عنوان + خلاصه + بخش + نویسنده) در فید اصلی و یازده فید بخش — `query` (مثلاً «Diepholz» یا «Bremen»)، `limit` بین ۱ تا ۴۰. جدیدترین اول، بدون تکرار لینک |
| `kreiszeitung_by_author` | تازه‌ترین خبرهای kreiszeitung.de از یک نویسنده (فیلد dc:creator فیدها) در فید اصلی و بخش‌ها — `author` (مثلاً «Malin Friedrich»، تطابق زیررشته‌ای، بدون حساسیت به بزرگی و کوچکی حروف)، `limit` بین ۱ تا ۴۰. حدود دو سوم موارد فید نویسنده ندارند و هرگز تطابق نمی‌یابند |
| `kreiszeitung_sections` | بخش‌های kreiszeitung.de با آدرس فیدهای رسمی RSS آن‌ها — politik, sport, lokales, deutschland, welt, wirtschaft, kultur, verbraucher, wissen, boulevard, leben |
| `kreiszeitung_get_article` | متن کامل یک صفحهٔ مقالهٔ kreiszeitung.de (پاراگراف‌های `<article>` رندرشده در سرور) — `url`: آدرس مقالهٔ kreiszeitung.de (‎/boulevard/<slug>-zr-<id>.html). عنوان، زمان انتشار، نویسنده (در خبرهای خبرگزاری بدون بایلاین خالی است)، بخش، متن و تعداد واژه‌ها را برمی‌گرداند. صفحهٔ پولی، در صورت وجود، فقط `paywalled: true` با خلاصه را برمی‌گرداند (یا نمونهٔ رایگان، اگر صفحه نمونه داشته باشد). آدرس‌های فید، صفحهٔ اصلی و لینک‌های خارجی رد می‌شوند |
| `kreiszeitung_health` | بررسی دسترسی (ok / blocked / error) — یک درخواست مؤدبانه |

خروجی نمونه (`kreiszeitung_latest` با `limit` برابر ۱):

```json
{"feed_title": "kreiszeitung.de - Startseite", "total_results": 40, "count": 1,
 "items": [
  {"title": "Arzt sah nur Stress: Monia (44) erfährt per App von Krebs – und kämpft um neues 40.000-Euro-Medikament",
   "link": "https://www.kreiszeitung.de/welt/bauchspeicheldruesenkrebs-monia-44-kaempft-um-us-wirkstoff-zr-94630401.html",
   "description": "Erst wurden ihre Schmerzen als Stress abgetan, dann kam die Krebsdiagnose per App. Nun kämpft eine 44-jährige Mutter um ein neues Medikament gegen ihren Tumor.",
   "published": "2026-12-09T10:23:02+00:00",
   "section": "welt", "author": "",
   "image_url": "https://www.kreiszeitung.de/assets/images/45/184/45184337-bauchspeicheldruesenkrebs-wird-haeufig-erst-in-einem-fortgeschrittenen-stadium-entdeckt-symbolbild-1Qef.jpg"},
  ...]}
```

نکته‌ها:
- سرور فیدهای رسمی **RSS** را می‌خواند — فید اصلی `https://www.kreiszeitung.de/rssfeed.rdf` (۴۰ مورد، عنوان کانال «kreiszeitung.de - Startseite»، بررسی زنده در ۹ دسامبر ۲۰۲۶) و یازده فید بخش `https://www.kreiszeitung.de/<section>/rssfeed.rdf` (هر کدام ۴۰ مورد، فرهنگ ۱۸ مورد: politik, sport, lokales, deutschland, welt, wirtschaft, kultur, verbraucher, wissen, boulevard, leben — همه بررسی زنده در ۹ دسامبر ۲۰۲۶؛ فیدهای بخش موارد متفاوتی دارند، فید اصلی فقط در ۹ مورد از ۴۰ مورد با سیاست، در ۲ مورد با ورزش، در ۴ مورد با محلی، در ۱ مورد با آلمان، در ۰ مورد با جهان، در ۳ مورد با اقتصاد، در ۰ مورد با فرهنگ، در ۵ مورد با مصرف‌کننده، در ۳ مورد با دانش، در ۵ مورد با بلوار و در ۴ مورد با زندگی هم‌پوشانی دارد).
- **سه فید عین فید اصلی‌اند و بخش نیستند:** ‎/bayern/rssfeed.rdf‎، ‎/panorama/rssfeed.rdf‎ و ‎/meinung/rssfeed.rdf‎ هر کدام ۴۰ از ۴۰ مورد با فید اصلی هم‌پوشانی دارند (عنوان کانال آن‌ها حتی «kreiszeitung.de - Startseite» است). `kreiszeitung_by_section` آن‌ها را رد می‌کند، مثل فید خالی آب‌وهوای tz.de.
- **موارد فید نویسنده و تصویر دارند، ولی دسته‌بندی ندارند** — بخش از مسیر لینک به دست می‌آید (‎/politik/‎، ‎/sport/‎ و …). ۱۲ مورد از ۴۰ مورد فید اصلی نویسندهٔ `dc:creator` دارند؛ هر ۴۰ مورد تصویر `media:thumbnail` (۱۲۰۰×۶۷۵) دارند. هر ۴۰ لینک نمونه‌برداری‌شدهٔ فید در kreiszeitung.de هستند — لینک خارجی دیده نشد، ولی محافظ باقی می‌ماند.
- **متن مقاله، صادقانه:** صفحات kreiszeitung.de **یک بلوک JSON-LD دارند — یک WebPage که mainEntity آن یک NewsArticle است** (headline، description، datePublished، author — بدون articleBody و بدون کلید isAccessibleForFree) — متن از پاراگراف‌های `<article>` خوانده می‌شود. تگ اسکریپت از ویژگی type **نقل‌قول‌دار** استفاده می‌کند (`<script type="application/ld+json">`)؛ عبارت منظم JSON-LD شکل بدون نقل‌قول را هم که در سایت خواهر op-online.de به کار می‌رود، می‌پذیرد. پاراگراف‌های اضافی حذف می‌شوند: خط تاریخ «Stand: …» (به‌عنوان تاریخ تجزیه می‌شود)، بایلاین «Von: …» (به‌عنوان نویسنده نگه داشته می‌شود — «Von: Malin Friedrich» در نمونهٔ بلوار)، قطعهٔ جاوااسکریپت دکمهٔ اشتراک‌گذاری «KommentareDruckenTeilen»، پاراگراف مستقل خلاصه (عین description در JSON-LD است — حذف می‌شود تا متن خلاصه را تکرار نکند) و پاراگراف‌های تبلیغاتی («Ihr Qualitäts-Ticket der …»، «Unser Newsletter versorgt Sie jeden Abend …»). خلاصه از description در JSON-LD می‌آید. اعتبار همکاری («Dieser Artikel entstand in Kooperation mit …») متن واقعی مقاله است و نگه داشته می‌شود. نمونه‌ها: مقالهٔ بلوار با ۷ پاراگراف / ۳۷۴ واژه، مقالهٔ زندگی/خودرو با ۵ پاراگراف / ۲۴۷ واژه. نویسندهٔ JSON-LD در مطالب دارای نام، یک شخص است («Malin Friedrich») ولی در خبرهای خبرگزاری، سازمان «kreiszeitung.de» است — نام سازمان نادیده گرفته می‌شود، پس خبرهای خبرگزاری نویسندهٔ «» دارند.
- **تاریخ از datePublished در JSON-LD می‌آید** («2026-12-09T11:18:53+0100») و در صورت نبود، از خط Stand و تگ `<time datetime="…">`. خط Stand فقط دقت دقیقه دارد، پس تاریخ مقالات وقتی از آن می‌آید، ثانیه‌اش ‎:00‎ است.
- **پی‌وال (دفاعی، تأییدنشده):** صفحات یک پرچم dataLayer با نام `isPaywallContent` دارند (در هر دو مقالهٔ نمونه false است) و هیچ کلید isAccessibleForFree در JSON-LD نیست — هیچ مقالهٔ پولی برای نمونه‌برداری یافت نشد. شاخهٔ پی‌وال (`isPaywallContent":true` یا `isAccessibleForFree=false` + متن خالی ← `paywalled: true` + خلاصه؛ صفحهٔ نشانه‌دار که هنوز متن دارد، آن متن را به‌عنوان نمونهٔ رایگان برمی‌گرداند) پیاده شده و با فیکسچرهای مصنوعی تست شده است؛ صفحه‌ای بدون متن قابل‌استفاده و بدون نشانگر پی‌وال خطا می‌دهد، هرگز ادعای پی‌وال ساختگی نمی‌سازد.
- **صفحهٔ ویدیویی نیست:** در هیچ فیدی لینک ویدیو یافت نشد (هر ۴۰ لینک فید اصلی به `.html` ختم می‌شوند) — شاخهٔ ویدیو وجود ندارد.
- **یادداشت نام:** `kreiszeitung-mcp` در PyPI و npm آزاد است (هر دو ۴۰۴) و رجیستری رسمی MCP هیچ سروری برای kreiszeitung.de فهرست نمی‌کند — مسیری کاملاً آزاد.
- داده‌ها: فیدهای عمومی RSS و صفحات مقالات kreiszeitung.de — بدون کلید، بدون ورود، فقط‌خواندنی.

## توسعه

```bash
python3 -m venv .venv && .venv/bin/pip install "mcp<2" httpx pytest
.venv/bin/pip install -e .
.venv/bin/python -m pytest tests/ -q
```

- `tests/test_domain.py` — آفلاین، فیدهای واقعی ضبط‌شده (فید اصلی ۴۰ مورد، سیاست ۴۰ مورد) به‌علاوهٔ دو صفحهٔ مقالهٔ واقعی (بلوار، زندگی/خودرو) و فیکسچرهای مصنوعی پی‌وال را تجزیه می‌کند
- `tests/test_live.py` — درخواست‌های زندهٔ محتاطانه به kreiszeitung.de

تست‌ها: ۳۸ از ۳۸ سبز (۲۹ آفلاین + ۹ زنده، ۹ دسامبر ۲۰۲۶).

## مجوز

[PolyForm Noncommercial 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0/) — رایگان برای استفادهٔ شخصی و غیرتجاری؛ استفادهٔ تجاری به مجوز جداگانه نیاز دارد (به LICENSE مراجعه کنید).

---

Built by [Mohammad Abbasi](https://github.com/mohammad-abbasi-sh) — [Almanibama](https://almanibama.ir) · [mabbasi.ir](https://mabbasi.ir)
