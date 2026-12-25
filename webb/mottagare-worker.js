// Cloudflare Worker: tar emot förslag från släktsidan och skapar ett ärende i GitHub.
// Installeras enligt webb/cloudflare.md. Två hemligheter läggs in hos Cloudflare,
// aldrig i den här filen: GITHUB_TOKEN och TURNSTILE_SECRET.

const REPO = "wanyest/birath";
const SIDAN = "https://wanyest.github.io/birath/";
const URSPRUNG = new URL(SIDAN).origin;
const MARKE = "<!-- forslag-fran-webbsidan -->";
const ETIKETT = "webbförslag";
// skydd mot översvämning: fler förslag än så tas inte emot
const MAX_PER_TIMME = 10, MAX_PER_DYGN = 40;
const MAX_LANKAR = 5;

const VYER = {solfjadern: "Solfjädern", familj: "Familjen", tidslinje: "Tidslinjen", kartan: "Kartan", granska: "Att granska", fordjupning: "Fördjupning", logg: "Loggen"};
const TYPER = ["Rätta ett fel", "Lägga till uppgifter", "Berätta om en person som saknas", "Ta bort uppgifter om mig själv", "Annan synpunkt"];
const FALT = ["Namn", "Födelsedatum eller födelseort", "Dödsdatum", "Föräldrar", "Make eller maka", "Barn", "Yrke eller bostadsort", "Berättelse eller minne", "Annat"];

const text = (v, max) => typeof v === "string" ? v.replace(/\r\n?/g, "\n").trim().slice(0, max) : "";
const enRad = (v, max) => text(v, max).replace(/\s+/g, " ");
const ident = v => /^[a-z0-9-]{1,120}$/.test(v || "") ? v : "";
// Besökarens text läggs i kodblock: då blir @namn inga aviseringar och länkar, bilder och HTML visas som text.
const block = v => {
  const streck = "`".repeat(Math.max(3, ...(v.match(/`+/g) || []).map(s => s.length + 1)));
  return `${streck}text\n${v}\n${streck}`;
};
const kod = v => "`" + v.replace(/`/g, "'") + "`";

export function arende(d) {
  const vy = Object.hasOwn(VYER, d.vy) ? d.vy : "solfjadern";
  const typ = TYPER.includes(d.typ) ? d.typ : "Annan synpunkt";
  const person = ident(d.person), artikel = ident(d.artikel);
  const personnamn = enRad(d.personnamn, 150), artikelnamn = enRad(d.artikelnamn, 150);
  const falt = person && FALT.includes(d.falt) ? d.falt : "";
  const lank = `${SIDAN}#${vy}` + (person ? `/${person}` : artikel ? `/${artikel}` : "");
  const om = (person && personnamn) || (artikel && artikelnamn) || (d.typ === TYPER[2] ? "ny person" : VYER[vy]);
  const titel = `${typ}: ${om}${falt ? ` (${falt.toLowerCase()})` : ""}`.replace(/@/g, "(a)").slice(0, 200);
  const delar = [MARKE, "Förslag från webbsidan. Besökarens uppgifter nedan är inte kontrollerade.",
    [`**Sida:** ${VYER[vy]}`, `**Länk:** ${lank}`,
      person && `**Person:** ${kod(personnamn || person)} (${kod(person)})`,
      artikel && `**Artikel:** ${kod(artikelnamn || artikel)}`,
      enRad(d.avsnitt, 100) && `**Avsnitt:** ${kod(enRad(d.avsnitt, 100))}`,
      `**Typ:** ${typ}`, falt && `**Gäller:** ${falt}`].filter(Boolean).join("  \n")];
  for (const [rubrik, v] of [["Markerad text på sidan", text(d.markerat, 1000)], ["Förslag", text(d.text, 4000)], ["Källa", text(d.kalla, 1000)], ["Från", enRad(d.namn, 100)]])
    if (v) delar.push(`### ${rubrik}\n${block(v)}`);
  return {title: titel, body: delar.join("\n\n"), labels: [ETIKETT]};
}

const github = (env, vag, val = {}) => fetch(`https://api.github.com/repos/${REPO}${vag}`, {
  ...val,
  headers: {Authorization: `Bearer ${env.GITHUB_TOKEN}`, Accept: "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "birath-forslag", "Content-Type": "application/json"}
});

async function forManga(env) {
  const nu = Date.now();
  const r = await github(env, `/issues?state=all&per_page=100&since=${new Date(nu - 864e5).toISOString()}`);
  if (!r.ok) throw new Error(`GitHub ${r.status}`);
  const tider = (await r.json()).filter(a => a.body?.startsWith(MARKE)).map(a => nu - Date.parse(a.created_at));
  return tider.filter(t => t < 36e5).length >= MAX_PER_TIMME || tider.filter(t => t < 864e5).length >= MAX_PER_DYGN;
}

export default {
  async fetch(request, env) {
    const huvuden = {"Access-Control-Allow-Origin": URSPRUNG, "Access-Control-Allow-Methods": "POST, OPTIONS", "Access-Control-Allow-Headers": "Content-Type", Vary: "Origin"};
    const svar = (status, data) => Response.json(data, {status, headers: huvuden});
    const nej = (status, fel) => svar(status, {fel});
    if (request.method === "OPTIONS") return new Response(null, {status: 204, headers: huvuden});
    if (request.method !== "POST") return nej(405, "Här tas bara förslag från släktsidan emot.");
    if (request.headers.get("Origin") !== URSPRUNG) return nej(403, "Förslaget måste skickas från släktsidan.");

    let d;
    try {
      const rad = await request.text();
      if (rad.length > 30000) return nej(413, "Förslaget är för långt.");
      d = JSON.parse(rad);
    } catch { return nej(400, "Förslaget gick inte att läsa."); }
    if (!d || typeof d !== "object") return nej(400, "Förslaget gick inte att läsa.");
    // dolt fält som bara robotar fyller i
    if (d.fax) return svar(200, {ok: true});
    if (!text(d.text, 4000)) return nej(400, "Skriv vad det ska stå.");
    const lankar = [d.text, d.kalla, d.namn].join(" ").match(/https?:\/\//g) || [];
    if (lankar.length > MAX_LANKAR) return nej(400, "Förslaget har för många länkar.");

    try {
      const koll = await (await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", {
        method: "POST",
        body: new URLSearchParams({secret: env.TURNSTILE_SECRET, response: text(d.token, 2048), remoteip: request.headers.get("CF-Connecting-IP") || ""})
      })).json();
      if (!koll.success || koll.hostname !== new URL(SIDAN).hostname) return nej(403, "Kontrollen av att du inte är en robot gick inte igenom. Försök igen.");

      if (await forManga(env)) return nej(429, "Många förslag har kommit in på kort tid. Försök igen senare.");
      const r = await github(env, "/issues", {method: "POST", body: JSON.stringify(arende(d))});
      if (!r.ok) throw new Error(`GitHub ${r.status}`);
      const a = await r.json();
      return svar(200, {ok: true, url: a.html_url, nummer: a.number});
    } catch (e) {
      console.log("Förslaget kunde inte sparas:", e.message);
      return nej(502, "Förslaget kunde inte sparas just nu.");
    }
  }
};
