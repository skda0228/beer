// 2× PNG 내보내기 — Playwright(patchright) + 번들 Chromium
// 한일 맥주 계보도(beer-genealogy.html) 전체를 한 장으로 찍는다.
import { chromium } from '/opt/node22/lib/node_modules/playwright/index.mjs';
const br = await chromium.launch();
const cwd = 'file://' + process.cwd() + '/';

const p = await br.newPage({ viewport:{width:1400,height:1200}, deviceScaleFactor:2 });
await p.goto(cwd + 'beer-genealogy.html'); await p.waitForTimeout(900);
await p.screenshot({ path:'png/일본_한국_맥주_계보_통합.png', fullPage:true });
await p.close(); console.log('png/일본_한국_맥주_계보_통합.png');
await br.close();
