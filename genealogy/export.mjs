// 2× PNG 내보내기 — Playwright(patchright) + 번들 Chromium
// 일본·한국 낱장 그림은 통합본(beer-genealogy.html) 안의 두 <figure>를 그대로 찍는다.
import { chromium } from '/opt/node22/lib/node_modules/playwright/index.mjs';
const br = await chromium.launch();
const cwd = 'file://' + process.cwd() + '/';

const p1 = await br.newPage({ viewport:{width:1400,height:1000}, deviceScaleFactor:2 });
await p1.goto(cwd + 'beer-genealogy.html'); await p1.waitForTimeout(700);
for (const [sel, out] of [
  ['#jp figure', 'png/일본_맥주_계보_인포그래픽.png'],
  ['#kr figure', 'png/한국_맥주_계보_인포그래픽.png'],
]) {
  await p1.locator(sel).first().screenshot({ path: out });
  console.log(out);
}
await p1.close();

// 통합 페이지는 전체 스크롤 캡처
const p = await br.newPage({ viewport:{width:1400,height:1200}, deviceScaleFactor:2 });
await p.goto(cwd + 'beer-genealogy.html'); await p.waitForTimeout(900);
await p.screenshot({ path:'png/일본_한국_맥주_계보_통합.png', fullPage:true });
await p.close(); console.log('png/일본_한국_맥주_계보_통합.png');
await br.close();
