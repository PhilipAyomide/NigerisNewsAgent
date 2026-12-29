-- Punch report metadata. Run in Supabase SQL Editor.
begin;
insert into newsroom.articles (source_id, title, url, published_at)
select s.id, a.title, a.url, a.published_at
from (values
    ('Obi, Kwankwaso vow to tackle insecurity, hunger', 'https://punchng.com/obi-kwankwaso-vow-to-tackle-insecurity-hunger/?utm_source=rss.punchng.com&utm_medium=web', '2026-12-29T03:12:42+00:00'::timestamptz),
    ('Akpabio: Opposition parties sleeping as APC prepares for 2027', 'https://punchng.com/akpabio-opposition-parties-sleeping-as-apc-prepares-for-2027/?utm_source=rss.punchng.com&utm_medium=web', '2026-12-29T03:09:39+00:00'::timestamptz)
) as a(title, url, published_at)
join newsroom.sources s on s.name = 'Punch'
on conflict (url) do update set
    title = excluded.title,
    published_at = excluded.published_at;
commit;
