/**
 * Tar emot rättelser från webbsidan och lägger dem som rader i ett Google-kalkylark.
 * Inget i släktträdet ändras. Se rattelser.md för hur det sätts upp.
 */
var KOLUMNER = ["typ", "person", "id", "falt", "text", "kalla", "namn", "kontakt"];

function doPost(e) {
  try {
    if (e.postData.contents.length > 10000) return svar(false);
    var d = JSON.parse(e.postData.contents);
    if (d.webbplats) return svar(true); // dolt fält som bara robotar fyller i
    if (!d.text || !d.namn) return svar(false);
    var rad = KOLUMNER.map(function (k) { return sakert(d[k]); });
    var las = LockService.getScriptLock();
    las.waitLock(10000);
    var blad = SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
    if (blad.getLastRow() === 0) blad.appendRow(["tid", "status"].concat(KOLUMNER));
    blad.appendRow([new Date(), "ny"].concat(rad));
    las.releaseLock();
    return svar(true);
  } catch (fel) {
    return svar(false);
  }
}

// Text som börjar med = + - @ får inte tolkas som en formel i kalkylarket.
function sakert(v) {
  var s = String(v || "").slice(0, 4000);
  return /^[=+\-@\t\r]/.test(s) ? "'" + s : s;
}

function svar(ok) {
  return ContentService.createTextOutput(JSON.stringify({ ok: ok }))
    .setMimeType(ContentService.MimeType.JSON);
}
