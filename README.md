# پروژه مسیریاب مترو با پیمایش گراف

این پروژه یک شبکه مترو را به‌صورت گراف بدون‌جهت و بدون‌وزن مدل می‌کند. رأس‌ها ایستگاه‌ها و یال‌ها اتصال مستقیم بین ایستگاه‌های متوالی هستند.

## قابلیت‌ها

- ساخت گراف با **Adjacency List** از فایل‌های CSV
- پیاده‌سازی مستقل BFS و DFS (بدون استفاده از پیاده‌سازی آماده کتابخانه‌ای)
- یافتن مسیر با کمترین تعداد حرکت با BFS
- یافتن مسیر با کمترین تعداد تعویض خط با BFS روی گراف خطوط
- DFS و Backtracking برای شمارش مسیرهای ساده تا حداکثر طول مشخص
- تشخیص چرخه در گراف بدون‌جهت
- محاسبه مرکز، شعاع و قطر شبکه با اجرای BFS از همه ایستگاه‌ها
- بررسی دسترسی شبکه پس از بسته‌شدن موقت یک ایستگاه
- خروجی فارسی مسیر، خطوط و راهنمای تعویض
- خروجی نقشه شماتیک SVG

## ساختار پروژه

```text
metro/
├── data/
│   ├── stations.csv
│   └── lines.csv
├── docs/
│   ├── project_description.md
│   └── report.md
├── src/metro/
│   ├── algorithms.py
│   ├── analysis.py
│   ├── data_loader.py
│   ├── graph.py
│   ├── presentation.py
│   ├── routing.py
│   └── visualization.py
├── tests/
│   └── test_project.py
├── .gitignore
└── main.py
```

## پیش‌نیازها

Python 3.10 یا جدیدتر. کد اصلی فقط از کتابخانه استاندارد پایتون استفاده می‌کند.

## اجرا در Linux / macOS

از ریشه پروژه:

```bash
PYTHONPATH=src python main.py --from "Tajrish" --to "Azadi Sq."
```

حالت پیش‌فرض کمترین تعویض خط است. برای کمترین تعداد ایستگاه:

```bash
PYTHONPATH=src python main.py --from "Tajrish" --to "Azadi Sq." --mode fewest-stations
```

در Windows PowerShell:

```powershell
$env:PYTHONPATH = "src"
python main.py --from "Tajrish" --to "Azadi Sq."
```

## سایر فرمان‌ها

```bash
# مرکز و قطر شبکه
PYTHONPATH=src python main.py --center

# تشخیص چرخه‌ها
PYTHONPATH=src python main.py --cycles

# اجرای DFS از یک ایستگاه
PYTHONPATH=src python main.py --dfs "Tajrish"

# مسیرهای ساده با حداکثر ۱۲ یال
PYTHONPATH=src python main.py --from "Tajrish" --to "Azadi Sq." --max-edges 12

# بررسی شبکه پس از بسته‌شدن یک ایستگاه
PYTHONPATH=src python main.py --from "Tajrish" --close "Imam Khomeini"

# ذخیره نقشه مسیر
PYTHONPATH=src python main.py --from "Tajrish" --to "Azadi Sq." --map
```

## قالب داده‌ها

`stations.csv`:

```csv
station
Tajrish
Imam Khomeini
```

`lines.csv`:

```csv
line,order,station
Line 1,1,Tajrish
Line 1,2,Imam Khomeini
```

ستون `order` ترتیب ایستگاه‌ها را روی هر خط مشخص می‌کند. ایستگاه‌های متوالی به هم متصل می‌شوند.

## اجرای تست‌ها

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## نکات مهم

- فایل‌های CSV فعلی صرفاً داده نمونه و آموزشی هستند و نقشه کامل و رسمی متروی تهران نیستند.
- کمترین تعداد تعویض خط با کمترین تعداد ایستگاه یکسان نیست؛ پروژه هر دو حالت را جداگانه ارائه می‌کند.
- در حالت `fewest-transfers`، هدف اصلی کمینه‌کردن تعداد تعویض خطوط است.
- در حالت `fewest-stations`، BFS تعداد یال‌ها/حرکت‌ها را کمینه می‌کند.
- نقشه SVG شماتیک است و موقعیت جغرافیایی واقعی ایستگاه‌ها را نشان نمی‌دهد.

## تحلیل پیچیدگی

با فرض V ایستگاه و E اتصال:

| الگوریتم | پیچیدگی زمانی |
|---|---|
| BFS | O(V + E) |
| DFS | O(V + E) |
| محاسبه مرکز و قطر با BFS از تمام رأس‌ها | O(V(V + E)) |
| شمارش همه مسیرهای ساده | در بدترین حالت نمایی |
| کمینه‌کردن تعویض خط با BFS روی گراف خطوط | O(L + I) برای L خط و I ارتباط بین خطوط |

جزئیات طراحی و آزمایش‌ها در [گزارش پروژه](docs/report.md) آمده است.
