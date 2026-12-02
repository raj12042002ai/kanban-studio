import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { KanbanBoard } from "@/components/KanbanBoard";
import { testBoard } from "@/test/board";

let chatBodies: { message: string; history: unknown[] }[];
let chatOk: boolean;

beforeEach(() => {
  chatBodies = [];
  chatOk = true;
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string, init?: RequestInit) => {
      if (url === "/api/chat") {
        const body = JSON.parse(init!.body as string);
        chatBodies.push(body);
        const board = structuredClone(testBoard);
        board.columns[0].cardIds = board.columns[0].cardIds.filter((id) => id !== "card-1");
        board.columns[4].cardIds.push("card-1");
        return {
          ok: chatOk,
          json: async () => ({ reply: `Reply ${chatBodies.length}`, board }),
        };
      }
      return { ok: true, json: async () => structuredClone(testBoard) };
    })
  );
});

afterEach(() => vi.unstubAllGlobals());

const renderBoard = async () => {
  render(<KanbanBoard />);
  await screen.findAllByTestId(/column-/i);
};

const send = async (text: string) => {
  await userEvent.type(screen.getByLabelText("Chat message"), text);
  await userEvent.click(screen.getByRole("button", { name: "Send" }));
};

describe("ChatSidebar", () => {
  it("sends a message, shows the reply and updates the board", async () => {
    await renderBoard();
    await send("Move card 1 to done");
    expect(await screen.findByText("Reply 1")).toBeInTheDocument();
    expect(screen.getByText("Move card 1 to done")).toBeInTheDocument();
    expect(within(screen.getByTestId("column-col-done")).getByTestId("card-card-1")).toBeInTheDocument();
    expect(within(screen.getByTestId("column-col-backlog")).queryByTestId("card-card-1")).toBeNull();
    expect(screen.getByLabelText("Chat message")).toHaveValue("");
  });

  it("sends conversation history", async () => {
    await renderBoard();
    await send("first");
    await screen.findByText("Reply 1");
    await send("second");
    await screen.findByText("Reply 2");
    expect(chatBodies[0]).toEqual({ message: "first", history: [] });
    expect(chatBodies[1]).toEqual({
      message: "second",
      history: [
        { role: "user", content: "first" },
        { role: "assistant", content: "Reply 1" },
      ],
    });
  });

  it("shows an error when the request fails", async () => {
    chatOk = false;
    await renderBoard();
    await send("hello");
    expect(await screen.findByText(/something went wrong/i)).toBeInTheDocument();
    expect(within(screen.getByTestId("column-col-backlog")).getByTestId("card-card-1")).toBeInTheDocument();
  });

  it("closes and reopens", async () => {
    await renderBoard();
    await userEvent.click(screen.getByRole("button", { name: "Close chat" }));
    expect(screen.queryByLabelText("Chat message")).toBeNull();
    await userEvent.click(screen.getByRole("button", { name: "AI Assistant" }));
    expect(screen.getByLabelText("Chat message")).toBeInTheDocument();
  });
});
