// Free ports for `npm start`. The workshop listens on three: the page you open, its API and the sandbox where learner
// code runs. Another program, such as the workshop of a second course, may already use one of them. The next free port
// is used instead, and a line says so. A port set by hand (WORKSHOP_UI_PORT and the others) is never changed.
import { createServer } from "node:net";

export const PORTS = [
  { name: "WORKSHOP_UI_PORT", port: 5173, label: "the workshop page" },
  { name: "WORKSHOP_API_PORT", port: 4317, label: "the workshop's API" },
  { name: "WORKSHOP_SANDBOX_PORT", port: 4318, label: "the sandbox" },
];
const TRIES = 50;

/** True when nothing on this computer listens on 127.0.0.1:port. */
export function isFree(port) {
  return new Promise((done) => {
    const server = createServer();
    server.once("error", () => done(false));
    server.listen({ port, host: "127.0.0.1", exclusive: true }, () => server.close(() => done(true)));
  });
}

/**
 * The port settings to add to `env`, and a message for each port that moved. Nothing changes in a GitHub codespace,
 * where the default ports are the ones that are forwarded.
 */
export async function choosePorts(env = process.env, free = isFree) {
  const settings = {};
  const messages = [];
  if (env.CODESPACES === "true") return { settings, messages };
  // Never hand out a port that another part of the workshop uses, whether by default or by hand.
  const taken = new Set(PORTS.map(({ name, port }) => Number(env[name] || port)));
  // A default port that was given by hand to another part is not free, even though nothing listens on it yet.
  const byHand = new Set(PORTS.filter(({ name }) => env[name]).map(({ name }) => Number(env[name])));
  for (const { name, port, label } of PORTS) {
    if (env[name] || (!byHand.has(port) && (await free(port)))) continue;
    let next = port + 1;
    while (next <= port + TRIES && (taken.has(next) || !(await free(next)))) next++;
    if (next > port + TRIES) throw new Error(`Ports ${port} to ${port + TRIES} are all in use. Close a program that uses one, or set ${name} to a free port.`);
    taken.add(next);
    settings[name] = String(next);
    messages.push(`Port ${port} is in use, so ${label} uses ${next}.`);
  }
  if (settings.WORKSHOP_UI_PORT) messages.push(`Open http://127.0.0.1:${settings.WORKSHOP_UI_PORT}`);
  return { settings, messages };
}
