-- Run in the Supabase SQL Editor after importing Punch reports.
select count(*) as punch_reports,
       max(a.collected_at) as latest_archive_import
from newsroom.articles a
join newsroom.sources s on s.id = a.source_id
where s.name = 'Punch';
