// Vintage Label Works - contact form.
//
// contact.html posts the form (multipart/form-data) here. This function e-mails it to you through Resend
// (https://resend.com/docs/api-reference/emails/send-email), with the visitor's files attached and Reply-To set
// to the visitor, so pressing Reply answers them directly. No third-party form service, no ads in the e-mail.
//
// Lives in the Supabase project that also runs Sign Design and Cut's activation-email, and reuses its secrets.
// Deploy:  supabase functions deploy vlw-contact --no-verify-jwt   (it is public: anyone may send the form)
// Database: run rate_limit.sql once (at most 5 messages an hour from one address, 40 a day in all).
// Secrets: RESEND_API_KEY, MAIL_FROM (already set). Optional: VLW_TO (where messages go),
//          VLW_MAIL_FROM (sender, e.g. "Vintage Label Works <contact@vintagelabelworks.com>" once that
//          domain is verified in Resend; otherwise the address in MAIL_FROM is used, under this site's name).

import { encodeBase64 } from "jsr:@std/encoding@1/base64";

const env = (name: string) => (Deno.env.get(name) ?? "").trim();
const SITE = "Vintage Label Works";
const DEFAULT_TO = "mattscher@hotmail.com";
const MAX_FILES = 8;
const MAX_BYTES = 15 * 1024 * 1024; // all files together
const OK_EXT = new Set([
  "jpg", "jpeg", "jfif", "png", "gif", "webp", "avif", "heic", "heif", "tif", "tiff", "bmp",
  "pdf", "svg", "ai", "eps", "dxf", "cdr", "psd", "zip",
]);

const cors = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
  "Access-Control-Allow-Headers": "content-type",
};
const reply = (status: number, body: Record<string, unknown>) =>
  new Response(JSON.stringify(body), { status, headers: { ...cors, "Content-Type": "application/json" } });

const esc = (s: string) =>
  s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const oneLine = (s: string) => s.replace(/[\r\n]+/g, " ").trim();

function sender(): string {
  const own = env("VLW_MAIL_FROM");
  if (own) return own;
  const from = env("MAIL_FROM");
  const addr = (from.match(/<([^>]+)>/)?.[1] ?? from).trim();
  return addr ? `${SITE} <${addr}>` : "";
}

/** May one more message be sent? "" yes, "you" / "all": too many (rate_limit.sql counts them). When the count itself
 *  can't be reached the message goes out: a customer's message matters more. */
async function tooMany(req: Request): Promise<string> {
  const url = env("SUPABASE_URL"), key = env("SUPABASE_SERVICE_ROLE_KEY");
  // (cf-connecting-ip first: the visitor can't write that one themselves)
  const ip = (req.headers.get("cf-connecting-ip") ?? req.headers.get("x-forwarded-for") ?? "").split(",")[0].trim().slice(0, 60);
  const headers: Record<string, string> = { apikey: key, "Content-Type": "application/json" };
  if (key.startsWith("eyJ")) headers.Authorization = `Bearer ${key}`;
  try {
    const r = await fetch(`${url}/rest/v1/rpc/vlw_contact_try`, { method: "POST", headers, body: JSON.stringify({ p_ip: ip }) });
    if (r.ok) return String(await r.json() ?? "");
    console.error(`vlw-contact: count ${r.status} ${await r.text()}`);
  } catch (e) {
    console.error(`vlw-contact: count ${String(e)}`);
  }
  return "";
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response(null, { headers: cors });
  if (req.method !== "POST") return reply(405, { error: "Use the form on the Contact page." });

  // far more than the files may be (checked again below): not even read
  if (Number(req.headers.get("content-length") ?? 0) > MAX_BYTES + 1024 * 1024) {
    return reply(413, { error: "The files are too big. Please keep them under 15 MB together." });
  }
  let form: FormData;
  try {
    form = await req.formData();
  } catch (_) {
    return reply(400, { error: "The form could not be read. Please try again." });
  }
  const field = (k: string) => String(form.get(k) ?? "").trim();

  // Hidden trap field: people never see it, robots fill it in. Pretend it worked.
  if (field("_honey")) return reply(200, { ok: true });

  const name = oneLine(field("name")).slice(0, 120);
  const email = oneLine(field("email")).slice(0, 200);
  const message = field("message").slice(0, 10000);
  const about = oneLine(field("about")).slice(0, 200);
  if (!name || !email || !message) return reply(400, { error: "Please fill in your name, email and message." });
  if (!/^[^\s@<>,;]+@[^\s@<>,;]+\.[^\s@<>,;]+$/.test(email)) {
    return reply(400, { error: "That email address doesn't look right. Please check it." });
  }

  const files = form.getAll("files").filter((f): f is File => f instanceof File && f.size > 0);
  if (files.length > MAX_FILES) return reply(400, { error: `Please attach at most ${MAX_FILES} files.` });
  let total = 0;
  for (const f of files) {
    const ext = (f.name.split(".").pop() ?? "").toLowerCase();
    if (!OK_EXT.has(ext)) {
      return reply(400, { error: `"${f.name}" can't be attached. Photos, PDF, SVG, AI, EPS, DXF or ZIP files are fine.` });
    }
    total += f.size;
  }
  if (total > MAX_BYTES) {
    return reply(400, { error: `The files add up to ${(total / 1048576).toFixed(1)} MB. Please keep them under 15 MB.` });
  }

  const apiKey = env("RESEND_API_KEY"), from = sender(), to = env("VLW_TO") || DEFAULT_TO;
  if (!apiKey || !from) {
    console.error("vlw-contact: RESEND_API_KEY or MAIL_FROM is not set");
    return reply(500, { error: "The form isn't working right now. Please email instead." });
  }

  const many = await tooMany(req);
  if (many) {
    return reply(429, { error: many === "you"
      ? "You've sent several messages in the last hour. Please try again later, or email instead."
      : "The form has had too many messages today. Please email instead." });
  }

  const attachments = [];
  for (const f of files) {
    attachments.push({ filename: f.name, content: encodeBase64(new Uint8Array(await f.arrayBuffer())) });
  }
  const list = files.map((f) => `${f.name} (${(f.size / 1024).toFixed(0)} KB)`);

  const subject = about ? `Label request: ${about} - from ${name}` : `New message from ${name} - ${SITE}`;
  const text = [
    `From: ${name} <${email}>`,
    ...(about ? [`About: ${about}`] : []),
    "",
    message,
    "",
    files.length ? `Attached: ${list.join(", ")}` : "No files attached.",
    "",
    "Reply to this email to answer them.",
  ].join("\n");
  const html = `<div style="font-family:Arial,sans-serif;font-size:15px;line-height:1.5;color:#222">
<p><b>${esc(name)}</b> &lt;<a href="mailto:${esc(email)}">${esc(email)}</a>&gt;${about ? `<br>About: ${esc(about)}` : ""}</p>
<p style="white-space:pre-wrap">${esc(message)}</p>
<p style="color:#666">${files.length ? `Attached: ${list.map(esc).join(", ")}` : "No files attached."}<br>
Reply to this email to answer ${esc(name)}.</p></div>`;

  try {
    const r = await fetch("https://api.resend.com/emails", {
      method: "POST",
      headers: { Authorization: `Bearer ${apiKey}`, "Content-Type": "application/json" },
      body: JSON.stringify({ from, to: [to], reply_to: email, subject, text, html, attachments }),
    });
    if (!r.ok) {
      console.error(`vlw-contact: Resend ${r.status} ${await r.text()}`);
      return reply(502, { error: "Your message couldn't be sent. Please try again in a minute." });
    }
    return reply(200, { ok: true });
  } catch (e) {
    console.error(`vlw-contact: ${String(e)}`);
    return reply(502, { error: "Your message couldn't be sent. Please try again in a minute." });
  }
});
