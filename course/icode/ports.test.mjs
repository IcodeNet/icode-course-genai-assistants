import { createServer } from "node:net";
import { expect, test } from "vitest";
import { choosePorts, isFree } from "./ports.mjs";

const busy = (...ports) => async (port) => !ports.includes(port);

test("the default ports stay when they are free", async () => {
  expect(await choosePorts({}, busy())).toEqual({ settings: {}, messages: [] });
});

test("a busy API port moves past the sandbox's port, and a message says so", async () => {
  const { settings, messages } = await choosePorts({}, busy(4317));
  expect(settings).toEqual({ WORKSHOP_API_PORT: "4319" });
  expect(messages).toEqual(["Port 4317 is in use, so the workshop's API uses 4319."]);
});

test("a second workshop gets three different ports and the address to open", async () => {
  const { settings, messages } = await choosePorts({}, busy(5173, 4317, 4318));
  expect(settings).toEqual({ WORKSHOP_UI_PORT: "5174", WORKSHOP_API_PORT: "4319", WORKSHOP_SANDBOX_PORT: "4320" });
  expect(messages.at(-1)).toBe("Open http://127.0.0.1:5174");
});

test("a port set by hand is never changed, and never given to another part", async () => {
  const { settings } = await choosePorts({ WORKSHOP_API_PORT: "5174" }, busy(5173, 5174));
  expect(settings).toEqual({ WORKSHOP_UI_PORT: "5175" });
});

test("a default port given by hand to another part counts as in use", async () => {
  const { settings } = await choosePorts({ WORKSHOP_API_PORT: "4318" }, busy());
  expect(settings).toEqual({ WORKSHOP_SANDBOX_PORT: "4319" });
});

test("nothing moves in a codespace", async () => {
  expect((await choosePorts({ CODESPACES: "true" }, busy(5173, 4317))).settings).toEqual({});
});

test("when no port is free, the error says what to do", async () => {
  await expect(choosePorts({}, async () => false)).rejects.toThrow("set WORKSHOP_UI_PORT to a free port");
});

test("isFree sees a program that is listening", async () => {
  const server = createServer();
  await new Promise((done) => server.listen(0, "127.0.0.1", done));
  const { port } = server.address();
  expect(await isFree(port)).toBe(false);
  await new Promise((done) => server.close(done));
  expect(await isFree(port)).toBe(true);
});
