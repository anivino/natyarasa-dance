import { describe, expect, it } from "vitest";
import { reminderStatusLabel, whatsAppNumber } from "@/lib/notifications";

describe("whatsAppNumber", () => {
  it("turns UK numbers into the international form WhatsApp links need", () => {
    expect(whatsAppNumber("07700 900000")).toBe("447700900000");
    expect(whatsAppNumber("+44 7700 900000")).toBe("447700900000");
    expect(whatsAppNumber("0044 (0)7700-900000")).toBe("447700900000");
  });

  it("keeps other countries' numbers as given", () => {
    expect(whatsAppNumber("+91 98765 43210")).toBe("919876543210");
  });

  it("returns nothing when there is no number", () => {
    expect(whatsAppNumber("  ")).toBe("");
  });
});

describe("reminderStatusLabel", () => {
  it("describes outbox statuses in plain words", () => {
    expect(reminderStatusLabel("ready_to_send")).toBe("Waiting to send");
    expect(reminderStatusLabel("sent")).toBe("Sent");
    expect(reminderStatusLabel("failed")).toBe("Failed");
    expect(reminderStatusLabel("pending_provider")).toBe("Not sent (manual)");
    expect(reminderStatusLabel("something_new")).toBe("something_new");
  });
});
