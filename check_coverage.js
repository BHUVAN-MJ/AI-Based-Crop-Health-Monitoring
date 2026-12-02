const fs = require('fs');
let trans = fs.readFileSync('static/js/translations.js', 'utf8');
trans += '\nglobalThis._T = { TRANSLATIONS, PHRASE_DICTIONARY, translateText };';
const vm = require('vm');
const sandbox = { 
  globalThis: {}, 
  window: {}, 
  document: { addEventListener: () => {} }, 
  localStorage: { getItem: () => null, setItem: () => {} }, 
  Node: { ELEMENT_NODE: 1, TEXT_NODE: 3 }, 
  NodeFilter: {} 
};
sandbox.globalThis = sandbox;
vm.createContext(sandbox);
vm.runInContext(trans, sandbox);
const { translateText, TRANSLATIONS, PHRASE_DICTIONARY } = sandbox._T;

const html = fs.readFileSync('templates/index.html', 'utf8');

// Strip out scripts and styles
const cleanHtml = html
  .replace(/<script\b[^<]*(?:(?!<\/script>)<[^<]*)*<\/script>/gi, '')
  .replace(/<style\b[^<]*(?:(?!<\/style>)<[^<]*)*<\/style>/gi, '')
  .replace(/<!--[\s\S]*?-->/g, '');

// 1. Check all data-i18n keys
const i18nRegex = /\bdata-i18n=["']([^"']+)["']/gi;
let m;
const missingKeys = { kn: [], hi: [] };
let totalI18n = 0;
while ((m = i18nRegex.exec(cleanHtml)) !== null) {
  totalI18n++;
  const key = m[1];
  if (!TRANSLATIONS.kn[key]) missingKeys.kn.push(key);
  if (!TRANSLATIONS.hi[key]) missingKeys.hi.push(key);
}

console.log('Total data-i18n attributes found:', totalI18n);
console.log('Missing data-i18n keys in kn:', missingKeys.kn.length, missingKeys.kn);
console.log('Missing data-i18n keys in hi:', missingKeys.hi.length, missingKeys.hi);

// 2. Check remaining text nodes that do NOT have data-i18n on their parent tag
// Remove tags that have data-i18n
const withoutI18n = cleanHtml.replace(/<([a-z0-9]+)[^>]*\bdata-i18n=["'][^"']+["'][^>]*>([\s\S]*?)<\/\1>/gi, '');

const textRegex = />([^<]+)</g;
let match;
const untranslated = new Set();
let totalTextNodes = 0;
let translatedKnCount = 0;
let translatedHiCount = 0;

while ((match = textRegex.exec(withoutI18n)) !== null) {
  let text = match[1].trim();
  if (!text) continue;
  // Ignore pure punctuation, numbers, symbols, single characters
  if (/^[\s0-9.,:;%°'"/\\#\-_+*()|•@~!?&]+$/.test(text)) continue;
  if (/^[0-9]+(\.[0-9]+)?$/.test(text)) continue;

  totalTextNodes++;
  const resKn = translateText(text, 'kn');
  const resHi = translateText(text, 'hi');

  if (resKn !== text) translatedKnCount++;
  if (resHi !== text) translatedHiCount++;

  if (resKn === text && resHi === text) {
    untranslated.add(text);
  }
}

console.log('\nRemaining non-i18n text nodes:', totalTextNodes);
console.log('Translated kn:', translatedKnCount, 'Translated hi:', translatedHiCount);
console.log('Untranslated remaining texts count:', untranslated.size);
if (untranslated.size > 0) {
  console.log('List of untranslated:');
  Array.from(untranslated).forEach(t => console.log(' - ' + JSON.stringify(t)));
}
