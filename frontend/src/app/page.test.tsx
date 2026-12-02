import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import Home from "@/app/page";
import { testBoard } from "@/test/board";

const mockFetch = (signedIn: boolean) => {
  let session = signedIn;
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string, init?: RequestInit) => {
      if (url === "/api/login") {
        const body = JSON.parse(init!.body as string);
        session = body.username === "user" && body.password === "password";
        return { ok: session, json: async () => ({ username: "user" }) };
      }
      if (url === "/api/logout") {
        session = false;
        return { ok: true, json: async () => ({}) };
      }
      if (url === "/api/board") {
        return { ok: true, json: async () => structuredClone(testBoard) };
      }
      return { ok: session, json: async () => ({ username: "user" }) };
    })
  );
};

const signIn = async (password: string) => {
  await userEvent.type(await screen.findByLabelText("Username"), "user");
  await userEvent.type(screen.getByLabelText("Password"), password);
  await userEvent.click(screen.getByRole("button", { name: "Sign in" }));
};

afterEach(() => vi.unstubAllGlobals());

describe("Home", () => {
  it("shows login when signed out", async () => {
    mockFetch(false);
    render(<Home />);
    expect(await screen.findByRole("button", { name: "Sign in" })).toBeInTheDocument();
    expect(screen.queryByText("Kanban Studio", { selector: "h1" })).toBeInTheDocument();
    expect(screen.queryAllByTestId(/column-/)).toHaveLength(0);
  });

  it("shows the board when signed in", async () => {
    mockFetch(true);
    render(<Home />);
    expect(await screen.findAllByTestId(/column-/)).toHaveLength(5);
  });

  it("signs in with valid credentials", async () => {
    mockFetch(false);
    render(<Home />);
    await signIn("password");
    expect(await screen.findAllByTestId(/column-/)).toHaveLength(5);
  });

  it("shows an error for invalid credentials", async () => {
    mockFetch(false);
    render(<Home />);
    await signIn("wrong");
    expect(await screen.findByRole("alert")).toHaveTextContent("Invalid");
    expect(screen.queryAllByTestId(/column-/)).toHaveLength(0);
  });

  it("logs out", async () => {
    mockFetch(true);
    render(<Home />);
    await userEvent.click(await screen.findByRole("button", { name: "Log out" }));
    expect(await screen.findByRole("button", { name: "Sign in" })).toBeInTheDocument();
  });
});
