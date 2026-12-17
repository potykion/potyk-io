---
name: tinvest-buy-rebalance
description: >-
  Покупает бумаги по скрину ребалансировки Snowball (колонка «Изменение», шт)
  на брокерский счёт через T-Invest MCP (best price). Use when the user asks
  купить / докупить / ребаланс / ребалансировка, кидает скрин snowball-income
  с «Изменение», говорит «на Вечный», или /tinvest-buy-rebalance.
---

# Покупка по ребалансу Snowball → T-Invest

## Когда применять

Пользователь кидает скрин ребалансировки (обычно snowball-income.com → Инструменты → Ребалансировка) и просит купить / докупить на счёт (часто **Вечный**). В колонке **Изменение** — сколько **шт** докупить (положительные числа).

## Токены

В `C:\Users\admin\.cursor\mcp.json` → `mcpServers.t-invest.headers.Authorization`:

| Роль | Что должно быть в MCP |
|---|---|
| Обычная работа | Bearer **read-all** (чтение всех счетов) |
| Покупки | Временно Bearer **trade** токена нужного счёта |

1. Перед заявками подставь **trade**-токен счёта (пользователь даёт в чате, если протух).
2. После всех FILL — **сразу верни read-all** токен.
3. Не коммить `mcp.json` (секреты).

Trade-токен «Вечный» и read-all пользователь присылает сам; в скилл не хардкодить.

## Счёт

- Имя по умолчанию: **Вечный**
- `accountId`: из `invest_list_accounts` / `invest_list_broker_accounts` по `name` (подстрока «вечн»)
- Известный id (может смениться): `2171216902` — всё равно сверять по имени

## Парсинг скрина

Из колонки **Изменение** взять только строки с **положительным** числом шт. Ноль / пусто — пропуск. Суммы ₽ на скрине — ориентир, не аргумент ордера.

Типичные тикеры «Вечный»:

| Snowball | T-Invest `instrumentId` | Заметки |
|---|---|---|
| FIVE / КЦ ИКС 5 | `X5_TQBR` | FIVE_TQBR не торгуется |
| SBER | `SBER_TQBR` | lot=1 |
| LKOH | `LKOH_TQBR` | lot=1 |
| T | `T_TQBR` | lot=1 |
| MOEX | `MOEX_TQBR` | **lot=10** → `quantity = шт / 10` |
| GOLD | `GOLD_TQBR` | не TQTF |
| XSECUR | `XSECUR_TQBR` | ETF, нужен квал |
| LQDT / RUB | — | обычно без целевой доли, не покупать |

Неизвестный тикер → `invest_find_instrument` + `invest_get_trading_statuses` (нужен `NORMAL_TRADING`).

## Лоты

`invest_create_order.quantity` — **лоты**, не шт.

1. `invest_get_share` / `invest_get_etf` → поле `lot`
2. `shares % lot == 0`, иначе стоп и спросить
3. `quantity = shares // lot`

## Перед покупкой

```
- [ ] 1. Trade-токен в mcp.json
- [ ] 2. invest_list_accounts → accountId нужного счёта, FULL_ACCESS
- [ ] 3. invest_get_positions → хватает ли RUB (money)
- [ ] 4. Сверить тикеры/лоты/trading status
- [ ] 5. Выставить ORDER_TYPE_BESTPRICE BUY, confirmMarginTrade=false
- [ ] 6. Дождаться FILL по каждой
- [ ] 7. Вернуть read-all в mcp.json
- [ ] 8. Краткий отчёт: тикер / шт / цена / сумма / orderId
```

Если кэша не хватает на весь список — сказать сумму нехватки, не частить без явной просьбы (или купить что влезает, если пользователь сказал «что влезет»).

## Ордер

Через MCP `user-t-invest` / `invest_create_order`:

- `direction`: `ORDER_DIRECTION_BUY`
- `orderType`: `ORDER_TYPE_BESTPRICE`
- `confirmMarginTrade`: `false` (наличные; иначе спросить)
- `instrumentId`: `TICKER_CLASSCODE` (напр. `SBER_TQBR`)

Не использовать market, если bestprice доступен.

## После

- `invest_get_positions` — остаток RUB и новые balance
- MCP снова на **read-all**
- В ответе пользователю — таблица исполненных + итог ₽

## Не делать

- Не оставлять trade-токен в MCP после покупок
- Не покупать FIVE вместо X5
- Не путать шт и лоты (особенно MOEX)
- Не коммитить токены / `mcp.json`
- Не продавать и не резать позиции без явной просьбы — скилл только про покупку по «Изменение»
