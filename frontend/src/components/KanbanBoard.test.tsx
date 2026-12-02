import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { KanbanBoard } from "@/components/KanbanBoard";

const getFirstColumn = () => screen.getAllByTestId(/column-/i)[0];

describe("KanbanBoard", () => {
  it("renders five columns", () => {
    render(<KanbanBoard />);
    expect(screen.getAllByTestId(/column-/i)).toHaveLength(5);
  });

  it("renames a column on blur", async () => {
    render(<KanbanBoard />);
    const column = getFirstColumn();
    const input = within(column).getByLabelText("Column title");
    await userEvent.clear(input);
    await userEvent.type(input, "New Name");
    expect(input).toHaveValue("New Name");
    expect(screen.queryByText("New Name", { selector: "div" })).toBeNull();
    await userEvent.tab();
    expect(screen.getByText("New Name", { selector: "div" })).toBeInTheDocument();
  });

  it("renames a column on Enter", async () => {
    render(<KanbanBoard />);
    const input = within(getFirstColumn()).getByLabelText("Column title");
    await userEvent.clear(input);
    await userEvent.type(input, "Ideas{Enter}");
    expect(screen.getByText("Ideas", { selector: "div" })).toBeInTheDocument();
  });

  it("restores the title when cleared", async () => {
    render(<KanbanBoard />);
    const input = within(getFirstColumn()).getByLabelText("Column title");
    await userEvent.clear(input);
    await userEvent.tab();
    expect(input).toHaveValue("Backlog");
  });

  it("edits a card", async () => {
    render(<KanbanBoard />);
    const column = getFirstColumn();
    await userEvent.click(
      within(column).getByRole("button", { name: "Edit Align roadmap themes" })
    );
    const title = within(column).getByLabelText("Edit title");
    const details = within(column).getByLabelText("Edit details");
    await userEvent.clear(title);
    await userEvent.type(title, "Updated title");
    await userEvent.clear(details);
    await userEvent.type(details, "Updated details");
    await userEvent.click(within(column).getByRole("button", { name: "Save" }));
    expect(within(column).getByText("Updated title")).toBeInTheDocument();
    expect(within(column).getByText("Updated details")).toBeInTheDocument();
    expect(within(column).queryByText("Align roadmap themes")).toBeNull();
  });

  it("cancels a card edit", async () => {
    render(<KanbanBoard />);
    const column = getFirstColumn();
    await userEvent.click(
      within(column).getByRole("button", { name: "Edit Align roadmap themes" })
    );
    await userEvent.type(within(column).getByLabelText("Edit title"), " changed");
    await userEvent.click(within(column).getByRole("button", { name: "Cancel" }));
    expect(within(column).getByText("Align roadmap themes")).toBeInTheDocument();
  });

  it("adds and removes a card", async () => {
    render(<KanbanBoard />);
    const column = getFirstColumn();
    const addButton = within(column).getByRole("button", {
      name: /add a card/i,
    });
    await userEvent.click(addButton);

    const titleInput = within(column).getByPlaceholderText(/card title/i);
    await userEvent.type(titleInput, "New card");
    const detailsInput = within(column).getByPlaceholderText(/details/i);
    await userEvent.type(detailsInput, "Notes");

    await userEvent.click(within(column).getByRole("button", { name: /add card/i }));

    expect(within(column).getByText("New card")).toBeInTheDocument();

    const deleteButton = within(column).getByRole("button", {
      name: /delete new card/i,
    });
    await userEvent.click(deleteButton);

    expect(within(column).queryByText("New card")).not.toBeInTheDocument();
  });
});
