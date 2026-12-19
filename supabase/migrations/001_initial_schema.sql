-- Digital Khata: fresh multi-tenant PostgreSQL schema.
-- Apply to a NEW Supabase project. Do not run against or import the legacy SQLite DB.

create extension if not exists pgcrypto;

create table public.shops (
  id uuid primary key default gen_random_uuid(),
  name text not null default 'My Shop' check (char_length(name) between 1 and 120),
  created_at timestamptz not null default now()
);

create table public.shop_members (
  shop_id uuid not null references public.shops(id) on delete cascade,
  user_id uuid not null references auth.users(id) on delete cascade,
  role text not null default 'owner' check (role in ('owner','staff')),
  created_at timestamptz not null default now(),
  primary key (shop_id, user_id)
);

-- A newly registered Auth user receives a private shop automatically.
create or replace function public.create_shop_for_new_user()
returns trigger
language plpgsql
security definer
set search_path = ''
as $$
declare
  new_shop_id uuid;
  shop_name text;
begin
  shop_name := coalesce(nullif(trim(new.raw_user_meta_data ->> 'shop_name'), ''), 'My Shop');
  insert into public.shops(name) values (shop_name) returning id into new_shop_id;
  insert into public.shop_members(shop_id, user_id, role)
    values (new_shop_id, new.id, 'owner');
  return new;
end;
$$;

 drop trigger if exists on_auth_user_created_create_shop on auth.users;
create trigger on_auth_user_created_create_shop
after insert on auth.users
for each row execute function public.create_shop_for_new_user();

create table public.customers (
  id uuid primary key default gen_random_uuid(),
  shop_id uuid not null references public.shops(id) on delete cascade,
  name text not null check (char_length(trim(name)) between 1 and 120),
  phone text,
  notes text,
  created_at timestamptz not null default now(),
  unique (shop_id, id)
);

create table public.shop_products (
  id uuid primary key default gen_random_uuid(),
  shop_id uuid not null references public.shops(id) on delete cascade,
  name text not null,
  unit text not null default 'kg',
  price numeric(12,2) not null check (price >= 0),
  active boolean not null default true,
  unique (shop_id, name),
  unique (shop_id, id)
);

create table public.orders (
  id uuid primary key default gen_random_uuid(),
  shop_id uuid not null references public.shops(id) on delete cascade,
  customer_id uuid not null,
  status text not null default 'confirmed' check (status in ('draft','confirmed','cancelled')),
  total numeric(12,2) not null check (total >= 0),
  message text,
  placed_at timestamptz not null default now(),
  deliver_on date,
  delivered_at timestamptz,
  foreign key (shop_id, customer_id) references public.customers(shop_id, id)
);

create table public.order_items (
  id uuid primary key default gen_random_uuid(),
  shop_id uuid not null references public.shops(id) on delete cascade,
  order_id uuid not null,
  product_id uuid,
  item_name text not null,
  quantity numeric(12,3) not null check (quantity > 0),
  unit text not null default 'kg',
  unit_price numeric(12,2) not null check (unit_price >= 0),
  line_total numeric(12,2) not null check (line_total >= 0),
  foreign key (shop_id, order_id) references public.orders(shop_id, id) on delete cascade,
  foreign key (shop_id, product_id) references public.shop_products(shop_id, id)
);

create table public.payments (
  id uuid primary key default gen_random_uuid(),
  shop_id uuid not null references public.shops(id) on delete cascade,
  customer_id uuid not null,
  amount numeric(12,2) not null check (amount > 0),
  paid_at timestamptz not null default now(),
  note text,
  foreign key (shop_id, customer_id) references public.customers(shop_id, id)
);

create table public.promises (
  id uuid primary key default gen_random_uuid(),
  shop_id uuid not null references public.shops(id) on delete cascade,
  customer_id uuid not null,
  kind text not null check (kind in ('payment','delivery')),
  due_on date not null,
  note text,
  done boolean not null default false,
  created_at timestamptz not null default now(),
  foreign key (shop_id, customer_id) references public.customers(shop_id, id)
);

create index customers_shop_name_idx on public.customers(shop_id, name);
create index orders_shop_placed_idx on public.orders(shop_id, placed_at desc);
create index orders_shop_customer_idx on public.orders(shop_id, customer_id);
create index payments_shop_customer_idx on public.payments(shop_id, customer_id);
create index promises_shop_due_idx on public.promises(shop_id, due_on) where done = false;

-- Enable row-level security on every tenant-owned table.
alter table public.shops enable row level security;
alter table public.shop_members enable row level security;
alter table public.customers enable row level security;
alter table public.shop_products enable row level security;
alter table public.orders enable row level security;
alter table public.order_items enable row level security;
alter table public.payments enable row level security;
alter table public.promises enable row level security;

create policy "members can read their shops" on public.shops
for select to authenticated using (
  exists (select 1 from public.shop_members m where m.shop_id = shops.id and m.user_id = (select auth.uid()))
);
create policy "owners can update their shops" on public.shops
for update to authenticated using (
  exists (select 1 from public.shop_members m where m.shop_id = shops.id and m.user_id = (select auth.uid()) and m.role = 'owner')
) with check (
  exists (select 1 from public.shop_members m where m.shop_id = shops.id and m.user_id = (select auth.uid()) and m.role = 'owner')
);
create policy "members can read their memberships" on public.shop_members
for select to authenticated using (user_id = (select auth.uid()));

-- Membership is checked inside Postgres, not trusted from a browser-supplied shop_id.
create policy "members manage their customers" on public.customers
for all to authenticated using (
  exists (select 1 from public.shop_members m where m.shop_id = customers.shop_id and m.user_id = (select auth.uid()))
) with check (
  exists (select 1 from public.shop_members m where m.shop_id = customers.shop_id and m.user_id = (select auth.uid()))
);
create policy "members manage their products" on public.shop_products
for all to authenticated using (
  exists (select 1 from public.shop_members m where m.shop_id = shop_products.shop_id and m.user_id = (select auth.uid()))
) with check (
  exists (select 1 from public.shop_members m where m.shop_id = shop_products.shop_id and m.user_id = (select auth.uid()))
);
create policy "members manage their orders" on public.orders
for all to authenticated using (
  exists (select 1 from public.shop_members m where m.shop_id = orders.shop_id and m.user_id = (select auth.uid()))
) with check (
  exists (select 1 from public.shop_members m where m.shop_id = orders.shop_id and m.user_id = (select auth.uid()))
);
create policy "members manage their order items" on public.order_items
for all to authenticated using (
  exists (select 1 from public.shop_members m where m.shop_id = order_items.shop_id and m.user_id = (select auth.uid()))
) with check (
  exists (select 1 from public.shop_members m where m.shop_id = order_items.shop_id and m.user_id = (select auth.uid()))
);
create policy "members manage their payments" on public.payments
for all to authenticated using (
  exists (select 1 from public.shop_members m where m.shop_id = payments.shop_id and m.user_id = (select auth.uid()))
) with check (
  exists (select 1 from public.shop_members m where m.shop_id = payments.shop_id and m.user_id = (select auth.uid()))
);
create policy "members manage their promises" on public.promises
for all to authenticated using (
  exists (select 1 from public.shop_members m where m.shop_id = promises.shop_id and m.user_id = (select auth.uid()))
) with check (
  exists (select 1 from public.shop_members m where m.shop_id = promises.shop_id and m.user_id = (select auth.uid()))
);

-- No anonymous access to shop or ledger data.
revoke all on public.shops, public.shop_members, public.customers, public.shop_products,
  public.orders, public.order_items, public.payments, public.promises from anon;
grant select, update on public.shops to authenticated;
grant select on public.shop_members to authenticated;
grant select, insert, update, delete on public.customers, public.shop_products,
  public.orders, public.order_items, public.payments, public.promises to authenticated;
