const fs = require('fs');
const html = fs.readFileSync('templates/index.html', 'utf8');

const regex = /<([a-z0-9]+)[^>]*\bdata-i18n=["']([^"']+)["'][^>]*>([\s\S]*?)<\/\1>/gi;
let match;
let count = 0;
while ((match = regex.exec(html)) !== null) {
  const key = match[2];
  const inner = match[3];
  if (/<[a-z0-9]+/i.test(inner)) {
    console.log('KEY:', key, '| TAG:', match[1], '| INNER:', inner.trim().replace(/\s+/g, ' ').slice(0, 80));
    count++;
  }
}
console.log('Total elements with data-i18n and child tags:', count);
