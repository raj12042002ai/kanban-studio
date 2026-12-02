# Frontend

NextJS 16 (App Router), React 19, TypeScript, Tailwind CSS 4. Drag and drop via `@dnd-kit`. Built as a static export (`output: "export"`) in the Docker build and served by FastAPI at `/`. The board is loaded from and saved to the backend (`/api/board`).

## Structure

- `src/app/layout.tsx` - root layout; loads Space Grotesk (display) and Manrope (body) fonts via `next/font/google`
- `src/app/page.tsx` - client component; calls `/api/me` on load, shows `LoginForm` when signed out, else `KanbanBoard` with a logout handler
- `src/lib/api.ts` - fetch helpers: `getMe`, `login`, `logout`, `fetchBoard`, `saveBoard`, `sendChat`
- `src/test/board.ts` - `testBoard` fixture (same as the backend default board), used by unit and e2e tests
- `src/components/LoginForm.tsx` - username/password form; shows an error on failed login
- `src/app/globals.css` - Tailwind import and color tokens as CSS variables (`--accent-yellow`, `--primary-blue`, `--secondary-purple`, `--navy-dark`, `--gray-text`, plus surface/stroke/shadow)
- `src/lib/kanban.ts` - data types (`Card`, `Column`, `BoardData`), `moveCard` (pure reorder/move logic), `createId`
- `src/components/KanbanBoard.tsx` - loads the board on mount, saves the whole board after every change; handles drag start/end, column rename, add, edit and delete card; renders header, columns, `DragOverlay` and `ChatSidebar`
- `src/components/KanbanColumn.tsx` - droppable column with an editable title (committed on blur or Enter; empty reverts), sortable card list, empty-state placeholder, `NewCardForm`
- `src/components/KanbanCard.tsx` - sortable card with Edit (inline title/details form, drag disabled while editing) and Remove buttons. dnd-kit `attributes` are not applied: only pointer dragging is used, and they made the card a `role=button` wrapping other buttons
- `src/components/ChatSidebar.tsx` - fixed right sidebar (open by default, collapsible to a floating button); keeps chat history in state, sends `{message, history}` to `/api/chat`, shows reply, replaces board state with the returned board
- `src/components/KanbanCardPreview.tsx` - static card used inside the drag overlay
- `src/components/NewCardForm.tsx` - collapsible form to add a card (title required, details optional)

## Data shape

```ts
BoardData = { columns: { id, title, cardIds[] }[], cards: Record<id, { id, title, details }> }
```

Column order is the `columns` array order; card order is each column's `cardIds` order.

## Tests

- Unit (Vitest + Testing Library, jsdom): `src/lib/kanban.test.ts` (`moveCard`), `src/components/KanbanBoard.test.tsx` (render, rename, add/edit/remove card), `src/app/page.test.tsx` (login, error, logout; mocked fetch), `src/components/ChatSidebar.test.tsx` (reply, board update, history, error, toggle).
- E2E (Playwright, Chromium): `tests/kanban.spec.ts` (signs in and resets the board via `PUT /api/board` first; load, persistence after reload, add, edit, delete, drag, rename), `tests/auth.spec.ts` (wrong password, session survives reload, logout), `tests/chat.spec.ts` (mocked chat updates board; live AI test runs only with `LIVE_AI=1`). Runs with 1 worker because tests share the real board. Targets `BASE_URL` (default `http://127.0.0.1:8000`), i.e. the running container.
- Run both in Docker with `scripts/test-frontend.ps1` / `.sh` (app must be running).

## Test hooks

- `data-testid="column-<columnId>"` on columns, `data-testid="card-<cardId>"` on cards
- Column title input has `aria-label="Column title"`; card buttons have `aria-label="Edit <title>"` / `"Delete <title>"`; edit inputs `"Edit title"` / `"Edit details"`
