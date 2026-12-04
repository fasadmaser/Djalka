alter table public.businesses add column if not exists map_icon jsonb;
notify pgrst, 'reload schema';
