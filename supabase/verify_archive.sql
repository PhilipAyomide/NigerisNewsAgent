-- Run after 001_news_archive.sql to inspect the archive tables.
select
    (select array_agg(table_name::text order by table_name)
     from information_schema.tables
     where table_schema = 'newsroom' and table_type = 'BASE TABLE') as tables,
    (select count(*) from newsroom.sources) as source_count;
