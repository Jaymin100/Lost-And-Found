# API reference and frontend guide

Backend is built to the API contract. This file adds the exact JSON shapes (the contract only
listed paths) and what the frontend needs to do. **Change a path or field here first.**

## Conventions
- JSON in and out, `snake_case`. Dates are ISO 8601 UTC, e.g. `"2026-11-09T18:42:00Z"`.
- Errors are always `{"error": "message"}` with: 400 bad input, 401 not logged in / wrong
  password, 404 not found, 413 photo too large (405 and 500 also possible).
- Login is a cookie session (set by the server). Same-origin `fetch` sends it automatically; if
  you ever call from another origin, use `credentials: "include"`.
- Item lists never contain photos. Load each photo with `<img src="/api/items/active/ID/photo">`.
- Send `Content-Type: application/json` on every POST that has a body.

## Endpoints and response shapes

| Method | Path | Who | Response |
|---|---|---|---|
| POST | `/api/auth/login` | Anyone | body `{"username","password"}` → `200 {"logged_in":true,"username":"..."}` or 401 |
| POST | `/api/auth/logout` | Admin | `200 {"logged_in":false}` |
| GET | `/api/auth/me` | Anyone | `200 {"logged_in":true,"username":"..."}` or `{"logged_in":false}` (never 401) |
| GET | `/api/item-types` | Anyone | `["Clothing","Electronics",...]` (10 strings) |
| GET | `/api/items/active` | Admin | array of items, newest first |
| GET | `/api/items/archive` | Admin | array of items + `archived_at`, newest archived first |
| POST | `/api/items` | Admin | body below → `201 {"id": 7}` |
| POST | `/api/items/<id>/archive` | Admin | `200 {"id":7,"archived":true}` or 404 |
| GET | `/api/items/active/<id>/photo` | Admin | image bytes, or 404 if no photo |
| GET | `/api/items/archive/<id>/photo` | Admin | same, archived |
| GET | `/api/public/summary` | Anyone | see below |

### Item object
```json
{ "id": 7, "label": "Blue bottle", "description": "Hydroflask", "type": "Water Bottle",
  "has_photo": true, "created_at": "2026-11-09T18:42:00Z", "archived_at": "..." }
```
`archived_at` appears only in the archive list. `description` can be `""`.
If `has_photo` is false, don't render an `<img>` (the photo URL would 404); show a placeholder.

### POST /api/items body
```json
{ "label": "Blue bottle", "description": "Hydroflask", "type": "Water Bottle",
  "photo": "<base64 string or data: URL>" }
```
- `label` required, max 100 chars. `type` required, must be one of `/api/item-types`.
- `description` and `photo` optional.
- Photo: JPEG, PNG or WebP, max 2 MB after decoding. Shrink it first (canvas, max ~1024px,
  `canvas.toDataURL("image/jpeg", 0.8)`) and send the result as `photo`.
- Errors: 400 for bad label/type/photo format, 413 if too large.

### GET /api/public/summary
```json
{ "total": 12,
  "counts_by_type": { "Clothing": 3, "Keys": 2, "...": 0 },
  "recent": [ { "type": "Keys", "created_at": "2026-11-27T10:00:00Z" } ] }
```
`counts_by_type` always has all 10 types. `recent` is items added in the last 7 days, newest
first. Compute "yesterday" / "3 days ago" in the browser from `created_at`.

## Frontend checklist (Jacob)

**`api.js`** — one wrapper around `fetch` that:
1. Sets the JSON header and parses the JSON body.
2. On a non-2xx response, throws an Error with `body.error`.
3. On **401 from an admin call**, does `location.hash = "#/login"` (don't do this for
   `/api/auth/login` itself, where 401 means wrong password — show the message instead).

Then one function per endpoint: `login`, `logout`, `me`, `getItemTypes`, `getActive`,
`getArchive`, `addItem`, `archiveItem`, `getSummary`, plus helpers `photoUrl(id, archived)`.

**`app.js`** (hash router) — routes: `#/` guest, `#/login`, `#/admin/active`, `#/admin/add`,
`#/admin/archive`; anything else → `#/`. Nav should call `me()` to show Login vs Logout.

**Pages**
- `#/` Guest: `getSummary()` → total, per-type counts, recent list with relative dates, plus the
  static where-to-claim text. No details or photos ever shown.
- `#/login`: on load, if `me().logged_in` → `#/admin/active`. On submit → `login()` → go to
  `#/admin/active`; show the error message on 401.
- `#/admin/active`: `getActive()`; table with photo (only if `has_photo`), label, description,
  type, date added. Archive button → `confirm()` → `archiveItem(id)` → reload list. Link to Add.
- `#/admin/add`: type dropdown from `getItemTypes()`; photo picker → shrink → base64; Save →
  `addItem()` → go to `#/admin/active`. Show 400/413 messages.
- `#/admin/archive`: `getArchive()`; same columns + date archived.

**Gotchas**
- Items auto-archive after 90 days (`ARCHIVE_AFTER_DAYS`), so an item can vanish from Active
  between loads. Always re-fetch after archiving instead of editing the list locally.
- Show dates in the viewer's local time: `new Date(created_at).toLocaleString()`.
- Escape item text before putting it in HTML (use `textContent`, not `innerHTML`) — labels and
  descriptions are free text typed by admins.
- Run the app with `flask --app app run --debug` and open http://localhost:5000 (same origin as
  the API, so no CORS setup is needed).

## Backend tests
```
python -m unittest tests.test_api -v
```
Needs MySQL running with the schema loaded. It creates and removes its own `_test_admin` and
`_t_` items only.
