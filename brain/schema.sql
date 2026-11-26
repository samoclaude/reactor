-- Мозговой хаб: общая таблица рекордов и прогресса.
-- Запустить один раз в Supabase (проект reactor-game) → SQL Editor → Run.
-- Строка на игрока (имя без учёта регистра). Читать, добавлять и обновлять может каждый с anon-ключом, удалять нельзя.
create table if not exists public.brain_players (
  name_key   text primary key check (char_length(name_key) between 1 and 16),
  player     text not null check (char_length(player) between 1 and 16),
  best       jsonb not null default '{}'::jsonb,
  lvl        int  not null default 1 check (lvl between 1 and 1000),
  xp         int  not null default 0 check (xp >= 0),
  streak     int  not null default 0 check (streak >= 0),
  games      int  not null default 0 check (games >= 0),
  state      jsonb not null default '{}'::jsonb check (pg_column_size(state) < 65536),
  updated_at timestamptz not null default now()
);
alter table public.brain_players enable row level security;
drop policy if exists "brain read" on public.brain_players;
drop policy if exists "brain insert" on public.brain_players;
drop policy if exists "brain update" on public.brain_players;
create policy "brain read"   on public.brain_players for select to anon, authenticated using (true);
create policy "brain insert" on public.brain_players for insert to anon, authenticated with check (true);
create policy "brain update" on public.brain_players for update to anon, authenticated using (true) with check (true);
grant select, insert, update on public.brain_players to anon, authenticated;
