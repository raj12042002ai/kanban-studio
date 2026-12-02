# Frontend

NextJS 16 (App Router), React 19, TypeScript, Tailwind CSS 4. Drag and drop via `@dnd-kit`. Currently a frontend-only demo: board state lives in React state and resets on reload.

## Structure

- `src/app/layout.tsx` - root layout; loads Space Grotesk (display) and Manrope (body) fonts via `next/font/google`
- `src/app/page.tsx` - renders `KanbanBoard` at `/`
- `src/app/globals.css` - Tailwind import and color tokens as CSS variables (`--accent-yellow`, `--primary-blue`, `--secondary-purple`, `--navy-dark`, `--gray-text`, plus surface/stroke/shadow)
- `src/lib/kanban.ts` - data types (`Card`, `Column`, `BoardData`), `initialData` (5 columns, 8 cards), `moveCard` (pure reorder/move logic), `createId`
- `src/components/KanbanBoard.tsx` - owns board state; handles drag start/end, column rename, add card, delete card; renders header, columns and `DragOverlay`
- `src/components/KanbanColumn.tsx` - droppable column with inline-editable title input, sortable card list, empty-state placeholder, `NewCardForm`
- `src/components/KanbanCard.tsx` - sortable card showing title and details, with a Remove button
- `src/components/KanbanCardPreview.tsx` - static card used inside the drag overlay
- `src/components/NewCardForm.tsx` - collapsible form to add a card (title required, details optional)

## Data shape

```ts
BoardData = { columns: { id, title, cardIds[] }[], cards: Record<id, { id, title, details }> }
```

Column order is the `columns` array order; card order is each column's `cardIds` order.

## Tests

- Unit (Vitest + Testing Library, jsdom): `src/lib/kanban.test.ts` (`moveCard`), `src/components/KanbanBoard.test.tsx` (render, rename, add/remove card). Run `npm run test:unit`.
- E2E (Playwright, Chromium): `tests/kanban.spec.ts` (load, add card, drag card between columns). Starts `next dev` on port 3000. Run `npm run test:e2e`.

## Test hooks

- `data-testid="column-<columnId>"` on columns, `data-testid="card-<cardId>"` on cards
- Column title input has `aria-label="Column title"`; delete button has `aria-label="Delete <title>"`

## Known gaps vs requirements

- Cards cannot be edited (only added and removed)
- No persistence, no sign in, no AI chat
