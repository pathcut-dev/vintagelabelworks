-- Vintage Label Works - contact form: how many messages may be sent (used by index.ts, run once in the SQL Editor).
-- A robot posting the form over and over would fill the inbox and use up the day's e-mails, which Sign Design and Cut's
-- activation e-mails share. 5 messages an hour from one internet address, 40 a day from everyone together.

create table if not exists public.vlw_contact_sends (
    id bigint generated always as identity primary key,
    at timestamptz not null default clock_timestamp(),
    ip text not null default ''
);
alter table public.vlw_contact_sends enable row level security;   -- no policies: only the secret key reaches it
revoke all on public.vlw_contact_sends from public, anon, authenticated;
create index if not exists vlw_contact_sends_at on public.vlw_contact_sends (at);

-- '' : may be sent (and is counted); 'you': too many from this address; 'all': too many today.
create or replace function public.vlw_contact_try(p_ip text)
returns text
language plpgsql security definer set search_path = public as $$
begin
    perform pg_advisory_xact_lock(hashtext('vlw_contact_try'));   -- one at a time, so many at once are all counted
    delete from public.vlw_contact_sends where at < now() - interval '1 day';
    if coalesce(p_ip, '') <> '' and
       (select count(*) from public.vlw_contact_sends where ip = p_ip and at > now() - interval '1 hour') >= 5 then
        return 'you';
    end if;
    if (select count(*) from public.vlw_contact_sends) >= 40 then return 'all'; end if;
    insert into public.vlw_contact_sends (ip) values (left(coalesce(p_ip, ''), 60));
    return '';
end $$;
revoke all on function public.vlw_contact_try(text) from public, anon, authenticated;
grant execute on function public.vlw_contact_try(text) to service_role;
