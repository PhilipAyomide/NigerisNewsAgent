-- Initial newsroom archive. Run once in the Supabase SQL Editor.
begin;

create schema newsroom;

create table newsroom.sources (
    id uuid primary key default gen_random_uuid(),
    name text not null unique,
    website text not null,
    rss_url text,
    enabled boolean not null default true,
    last_collected_at timestamptz,
    last_error text
);

create table newsroom.stories (
    id uuid primary key default gen_random_uuid(),
    title text not null,
    category text,
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

create table newsroom.articles (
    id uuid primary key default gen_random_uuid(),
    source_id uuid not null references newsroom.sources(id),
    story_id uuid references newsroom.stories(id),
    title text not null,
    url text not null unique,
    author text,
    summary text,
    published_at timestamptz,
    updated_at timestamptz,
    collected_at timestamptz not null default now()
);
create index articles_source_idx on newsroom.articles(source_id);
create index articles_story_idx on newsroom.articles(story_id);
create index articles_published_idx on newsroom.articles(published_at desc);

create table newsroom.story_updates (
    id uuid primary key default gen_random_uuid(),
    story_id uuid not null references newsroom.stories(id),
    article_id uuid references newsroom.articles(id),
    summary text not null,
    recorded_at timestamptz not null default now()
);
create index story_updates_story_idx on newsroom.story_updates(story_id);

create table newsroom.corrections (
    id uuid primary key default gen_random_uuid(),
    article_id uuid not null references newsroom.articles(id),
    kind text not null check (kind in ('correction', 'retraction')),
    original_claim text not null,
    correction_text text not null,
    source_url text not null,
    recorded_at timestamptz not null default now()
);
create index corrections_article_idx on newsroom.corrections(article_id);

insert into newsroom.sources (name, website) values
    ('Vanguard', 'https://www.vanguardngr.com'),
    ('Punch', 'https://punchng.com'),
    ('Nigerian Tribune', 'https://tribuneonlineng.com'),
    ('Premium Times', 'https://www.premiumtimesng.com'),
    ('Channels Television', 'https://www.channelstv.com'),
    ('The Guardian Nigeria', 'https://guardian.ng'),
    ('Daily Trust', 'https://dailytrust.com');

commit;
