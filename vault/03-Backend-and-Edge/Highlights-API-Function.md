---
title: Highlights API Cloudflare Pages Function
tags:
  - backend
  - edge
  - cloudflare
  - functions
  - kv
  - api
---

# Highlights API Cloudflare Pages Function

The **Highlights API** (`functions/api/highlights.js`) is a serverless edge endpoint deployed via Cloudflare Pages Functions. Mounted at the HTTP route `/api/highlights`, it provides cloud persistence, multi-device synchronization, and public profile sharing for cultivator text highlights and enlightenment notes created in [[Highlight-and-Notes-Engine]].

---

## 1. Cloudflare Pages Function Architecture

Under the Cloudflare Pages Functions convention, file system paths inside `functions/` automatically map to URL routes:
$$\text{functions/api/highlights.js} \longrightarrow \text{/api/highlights}$$

The function exports two lifecycle handlers executed within V8 isolates across Cloudflare's global edge network:
- `onRequestGet({ request, env })`: Handles highlight retrieval and public profile queries.
- `onRequestPost({ request, env })`: Handles authorized highlight persistence and cloud syncing.

```
+-----------------------------------------------------------------------------------+
|                           /api/highlights EDGE FUNCTION                           |
+-----------------------------------------------------------------------------------+
|  HTTP Request                                                                     |
|        |                                                                          |
|        +---> GET /api/highlights?user=NickName&public=true                        |
|        |     (Public profile view on Cultivator Profile / Account page)           |
|        |                                                                          |
|        +---> GET /api/highlights [Header: Authorization: Bearer <token>]           |
|        |     (Private retrieval of personal highlights on device login)           |
|        |                                                                          |
|        +---> POST /api/highlights [Header: Authorization: Bearer <token>]          |
|              (Cloud persistence triggered on highlight save/edit/delete)          |
+-----------------------------------------------------------------------------------+
```

---

## 2. Graceful Degradation Pattern (`local_only`)

A key architectural design requirement is that the application must function seamlessly even if the Cloudflare KV namespace binding (`env.HIGHLIGHTS_KV`) has not been configured in the Cloudflare Pages dashboard (e.g. during local static testing or branch previews).

```javascript
// functions/api/highlights.js:12-21
if (!env.HIGHLIGHTS_KV) {
  return new Response(JSON.stringify({
    errno: 0,
    status: 'local_only',
    message: 'HIGHLIGHTS_KV is not bound in Cloudflare Pages dashboard. Using local storage.',
    highlights: {}
  }), {
    headers: { 'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*' }
  });
}
```

Instead of crashing with an uncaught runtime exception or returning HTTP 500, the function returns **HTTP 200 OK** with `status: 'local_only'`. This signals to `reader.js` and `account.js` to preserve `localStorage` as the authoritative store without alerting the user with disruptive error banners.

---

## 3. GET Endpoint Specification (`onRequestGet`)

### Query Parameters & Key Resolution

| Parameter | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `user` | String | Conditional | Nickname of the target cultivator (used for public profile queries) |
| `public` | Boolean | Optional | When set to `'true'`, filters out any entries where `isPublic === false` |
| `Authorization` | Header | Conditional | Bearer session token used when `user` parameter is omitted |

### Key Resolution Logic
1. If `user` query parameter is supplied:
   $$\text{Key} = \text{"user\_hl:"} + \text{user}$$
2. If `user` is omitted, the function extracts the Bearer token from the `Authorization` request header:
   $$\text{Key} = \text{"token\_hl:"} + \text{token.slice}(0, 32)$$
3. If neither `user` nor `token` is present, returns **HTTP 400 Bad Request**:
   ```json
   { "errno": 1, "errmsg": "Missing user parameter or auth token", "highlights": {} }
   ```

### Privacy Filtering
When `public=true`, the endpoint iterates through the highlights map, actively omitting any note flagged as private:
```javascript
// functions/api/highlights.js:44-52
if (isPublicOnly) {
  const filtered = {};
  for (const [id, hl] of Object.entries(highlights)) {
    if (hl.isPublic !== false) {
      filtered[id] = hl;
    }
  }
  highlights = filtered;
}
```

---

## 4. POST Endpoint Specification (`onRequestPost`)

### Authentication & Authorization
Saving highlights requires an authenticated Waline session token (generated when logging into the discussion board documented in [[Waline-Integration]]):
- Header: `Authorization: Bearer <waline_session_token>`
- If the header is missing, blank, or improperly formatted, the endpoint returns **HTTP 401 Unauthorized**:
  ```json
  { "errno": 1, "errmsg": "Unauthorized: Waline token required for cloud sync" }
  ```

### Storage Operation
The request body expects `{ highlights: { ... } }`. Highlights are keyed in KV using the first 32 characters of the token hash to ensure security and prevent key-space collisions:
```javascript
// functions/api/highlights.js:89-98
const key = `token_hl:${token.slice(0, 32)}`;
await env.HIGHLIGHTS_KV.put(key, JSON.stringify(highlights));

return new Response(JSON.stringify({
  errno: 0,
  status: 'synced',
  count: Object.keys(highlights).length
}), {
  headers: { 'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*' }
});
```

---

## 5. Client Integration & Callers

- **Reader Client (`website/assets/reader.js`)**:
  `syncHighlightsToCloud(highlights)` posts the complete highlight dictionary on every text highlight creation, note update, or deletion.
- **Account Client (`website/assets/account.js`)**:
  When viewing a fellow cultivator's profile (`/account?user=NickName`), invokes `GET /api/highlights?user=NickName&public=true` to render their public enlightenment thoughts and annotations.

---

## 6. Connectivity & Cross-References

- **Parent MOC**: [[Edge-Architecture-MOC|Edge Architecture Master Index]]
- **Text Selection Engine**: [[Highlight-and-Notes-Engine|In-Reader Highlights & Floating Toolbar]]
- **Profile Rendering**: [[Account-Engine|Cultivator Account & Profile Engine]]
- **Edge Deployment**: [[Cloudflare-Pages-Hosting|Cloudflare Pages Static Hosting]]
- **Authentication Source**: [[Waline-Integration|Waline Cloudflare Worker & Cultivator Hierarchy]]
- **Environment Bindings**: [[Environment-Variables-and-Bindings|Environment Variables, Bindings & Storage Catalog]]
- **Vault Root**: [[Home|Vault Entry Point]]
