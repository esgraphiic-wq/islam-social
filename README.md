# سوشيال إسلام جرافيك

داشبورد متابعة الأربع منصات: https://esgraphiic-wq.github.io/islam-social/

- `src/data.json` مصدر البيانات. `src/template.html` شكل الصفحة.
- تحديث الأرقام: `python3 src/update.py <مجلد فيه ig.json fb.json tk.json yt.json meta.json>` ثم `python3 src/build.py` (شغّل build من جوه `src/`).
- `index.html` و`data.json` في الجذر بيتولّدوا من build، ماتعدّلهمش بالإيد.
- صور الفيديوهات في `thumbs/<id>.jpg` (270×480)، ولقطات المكتبة في `stock/`.
