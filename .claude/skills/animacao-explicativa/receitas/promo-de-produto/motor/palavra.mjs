// Checagem da regra universal: nenhuma palavra curta sozinha numa linha ou texto inteiro.
import { readFileSync } from "node:fs";
const s=readFileSync("filme/cenas.js","utf8");
const arr=[...s.matchAll(/frase\(\[([^\]]+)\]/g)].map(m=>m[1].split(",").map(x=>x.trim().replace(/^'|'$/g,"")));
const lin=[...s.matchAll(/linha\(\[([^\]]+)\]/g)].map(m=>m[1].split(",").map(x=>x.trim().replace(/^'|'$/g,"")));
const curto=l=>l.length===1&&l[0].replace(/[.,]/g,"").length<=4;
let ruim=0;for(const l of [...arr,...lin]){console.log(curto(l)?"RUIM":"ok  ",l.join(" "));if(curto(l))ruim++}
console.log("palavras soltas:",ruim);
const proib=/revolucione|transforme|liberte|desbloqueie|imagine|mágica|magia|o futuro|sem limites|\bpoder\b|potencial|próximo nível|redefin|criatividade|✦/i;
const soltos=[...s.matchAll(/txt\('([^']+)'/g)].map(m=>m[1]);
const textos=[...arr,...lin].flat().concat(soltos).join(" ");console.log("vocabulário proibido:",proib.test(textos)?"ACHOU":"nenhum");
