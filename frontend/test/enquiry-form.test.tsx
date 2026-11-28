import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import HomePage from "@/app/page";

function renderForm() {
  render(<HomePage />);
  const form = screen
    .getByRole("button", { name: /send inquiry/i })
    .closest("form") as HTMLFormElement;
  return within(form);
}

describe("enquiry form", () => {
  it("confirms a successful enquiry and clears the form", async () => {
    const fetchMock = vi
      .spyOn(globalThis, "fetch")
      .mockResolvedValue(new Response("{}", { status: 200 }));
    const user = userEvent.setup();
    const form = renderForm();

    await user.type(form.getByLabelText("Name"), "Asha Example");
    await user.type(form.getByLabelText("Email"), "asha@example.com");
    await user.click(form.getByRole("button", { name: /send inquiry/i }));

    await waitFor(() =>
      expect(form.getByText(/inquiry sent/i)).toBeInTheDocument(),
    );
    expect(fetchMock).toHaveBeenCalledWith(
      "/api/public/school/enquiries",
      expect.objectContaining({ method: "POST" }),
    );
    expect(form.getByLabelText("Name")).toHaveValue("");
  });
});
