---
type: Playbook
title: "Förslag utan GitHub-konto via Cloudflare"
description: "Steg för steg: koppla formuläret på släktsidan till GitHubs ärenden."
---

# Förslag utan GitHub-konto via Cloudflare

Besökaren fyller i formuläret på sidan. En liten tjänst hos Cloudflare (en Worker) kontrollerar att det inte är en robot och skapar ett ärende i [repots ärenden](https://github.com/wanyest/birath/issues). Gratisnivån räcker. Räkna med en kvart.

**Två värden är hemliga:** GitHub-nyckeln och Turnstiles ”Secret key”. Klistra bara in dem hos Cloudflare. Skriv dem aldrig i chatten, i repot eller på sidan.

## 1. Skaffa ett Cloudflare-konto

Registrera dig på [dash.cloudflare.com/sign-up](https://dash.cloudflare.com/sign-up).

## 2. Skapa robotskyddet (Turnstile)

1. Öppna **Turnstile** i Cloudflares meny och välj **Add widget**.
2. **Widget name:** `birath`.
3. Lägg till värdnamnet `wanyest.github.io` under **Hostname management**.
4. **Widget mode:** Managed. Välj **Create**.
5. Låt sidan vara öppen. Du behöver **Sitekey** (inte hemlig) och **Secret key** (hemlig).

## 3. Skapa GitHub-nyckeln

1. Öppna [ny nyckel med namn och rättighet ifyllda](https://github.com/settings/personal-access-tokens/new?name=birath-forslag&description=Skapar+arenden+fran+slaktsidan&expires_in=366&issues=write).
2. **Resource owner:** `wanyest`.
3. **Repository access:** Only select repositories, och välj bara `birath`.
4. Kontrollera under **Permissions** att det bara står **Issues: Read and write** (Metadata läggs till av sig självt).
5. Välj **Generate token** och kopiera nyckeln. Den visas bara en gång.

## 4. Skapa tjänsten (Worker)

1. Öppna **Workers & Pages** och välj **Create application**, sedan **Start with Hello World!**
2. Döp den till `birath-forslag` och välj **Deploy**. Första gången får du också välja en egen adress under `workers.dev`.
3. Välj **Edit code**. Ta bort allt som står där.
4. Öppna [mottagare-worker.js](https://github.com/wanyest/birath/blob/main/webb/mottagare-worker.js), tryck på knappen för att kopiera filen (**Copy raw file**), klistra in i redigeraren och välj **Deploy**.

## 5. Lägg in hemligheterna

1. Gå till tjänstens **Settings**, sedan **Variables and Secrets**, och välj **Add**.
2. Typ **Secret**, namn `GITHUB_TOKEN`, värde: nyckeln från steg 3.
3. Lägg till en till: typ **Secret**, namn `TURNSTILE_SECRET`, värde: **Secret key** från steg 2.
4. Välj **Deploy**.

## 6. Skicka två adresser till Claude

Ingen av dem är hemlig:

- tjänstens adress, som ser ut som `https://birath-forslag.något.workers.dev`
- **Sitekey** från steg 2

De skrivs in som `mottagare` och `turnstile` i [installningar.json](installningar.json), och sidan byggs om. Skicka sedan ett provförslag från sidan och stäng ärendet efteråt.

## Bra att veta

- Högst 10 förslag i timmen och 40 per dygn tas emot, så att ingen kan fylla repot med skräp. Gränserna står överst i [mottagare-worker.js](mottagare-worker.js).
- GitHub-nyckeln går ut efter ett år. Då skapar du en ny enligt steg 3 och byter värdet på `GITHUB_TOKEN`.
- Vill du stänga av: ta bort nyckeln på GitHub eller tjänsten hos Cloudflare. Töm `mottagare` i installningar.json så går formuläret tillbaka till förifyllda ärenden.
- Ändras koden i mottagare-worker.js behöver den klistras in på nytt enligt steg 4.
