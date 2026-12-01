import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import StudentPortalPage from "@/app/student/page";

function json(status: number, body: unknown) {
  return new Response(JSON.stringify(body), { status });
}

describe("student sign-in", () => {
  it("asks which child to sign in as when siblings share an email and password", async () => {
    const fetchMock = vi.spyOn(globalThis, "fetch").mockImplementation(async (input, init) => {
      const url = String(input);
      if (url === "/api/student/login") {
        const body = JSON.parse(String(init?.body));
        if (!body.student_id) {
          return json(409, {
            detail: {
              error: {
                message: "Choose which student to sign in as.",
                students: [
                  { id: "s-asha", name: "Asha" },
                  { id: "s-bala", name: "Bala" },
                ],
              },
            },
          });
        }
        return json(200, { student: { id: body.student_id, first_name: "Bala", assignments: [] } });
      }
      return json(401, { detail: { error: { message: "Please sign in to continue." } } });
    });
    const user = userEvent.setup();
    render(<StudentPortalPage />);

    await user.type(await screen.findByLabelText("Email"), "family@example.com");
    await user.type(screen.getByLabelText("Password"), "Family@1234");
    await user.click(screen.getByRole("button", { name: /^sign in$/i }));
    await user.click(await screen.findByRole("button", { name: /sign in as bala/i }));

    const loginBodies = fetchMock.mock.calls
      .filter(([input]) => String(input) === "/api/student/login")
      .map(([, init]) => JSON.parse(String(init?.body)));
    expect(loginBodies).toEqual([
      { email: "family@example.com", password: "Family@1234" },
      { email: "family@example.com", password: "Family@1234", student_id: "s-bala" },
    ]);
  });
});
