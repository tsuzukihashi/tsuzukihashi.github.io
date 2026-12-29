// トップのアプリのシートに見切れて出す、各アプリの LP の最初の画面を iPhone の幅で撮る。
//   node scripts/capture_lp_shots.mjs            … LP のあるアプリを全部撮る
//   node scripts/capture_lp_shots.mjs 6758856276,6849610576 … 指定した ID だけ撮る（App Store の ID をカンマでつなぐ）
//
// - LP の行き先は assets/data/app_urls.json（scripts/fetch_app_urls.rb が ASC から取る）
// - トップ自身・空欄・bento.me（プロフィールのページで LP ではない）は撮らない。シートはストアのスクショを出す
// - GA・広告は読み込ませない（撮るだけで LP の閲覧数や広告の表示が増えないように）
// - 書き出し先: assets/images/lp/<id>-ja.jpg と <id>-en.jpg、一覧は assets/data/lp_shots.json
//
// Playwright は使わない。このマシンの Google Chrome を headless で起動して --screenshot で撮り、
// macOS の sips で jpg にする（design/render.sh と同じく Chrome の headless を使う）。
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';

const run = promisify(execFile);
const PARALLEL = 6; // 同時に撮るアプリの数

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const CHROME = process.env.CHROME_BIN || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const W = 390;
const H = 760;
const SCALE = 2; // 780px 幅。シートの中では 390px 以下で出すので2倍で足りる
const UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1';
// GA・広告のドメインを 0.0.0.0 に向けて、読み込ませない
const BLOCK_RULES = [
  'www.googletagmanager.com', 'www.google-analytics.com', 'analytics.google.com',
  'pagead2.googlesyndication.com', 'googlesyndication.com', 'doubleclick.net', 'adservice.google.com',
].map((h) => `MAP ${h} 0.0.0.0`).join(', ');

const urls = JSON.parse(fs.readFileSync(path.join(ROOT, 'assets/data/app_urls.json'), 'utf8'));
const outDir = path.join(ROOT, 'assets/images/lp');
const listPath = path.join(ROOT, 'assets/data/lp_shots.json');
fs.mkdirSync(outDir, { recursive: true });
const list = fs.existsSync(listPath) ? JSON.parse(fs.readFileSync(listPath, 'utf8')) : {};
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'lpshot-'));

const isOwnLp = (u) => {
  if (!u) return false;
  const s = u.trim().replace(/^https?:\/\/(www\.)?/, '').replace(/\/+$/, '').replace(/\/index\.html$/, '');
  // tsuzukihashi.github.io はこのサイトの古い住所（トップへ転送される）
  if (s === '' || s === 'tsuzukit.com' || s === 'tsuzukihashi.github.io') return false;
  if (s.startsWith('bento.me')) return false;
  return true;
};

// トップに出すのはポートフォリオにあるアプリだけ（ASC には配信を止めたアプリも残っている）
const shown = new Set(JSON.parse(fs.readFileSync(path.join(ROOT, 'assets/data/apps.json'), 'utf8')).apps.map((a) => String(a.id)));
const only = process.argv[2] ? new Set(process.argv[2].split(',')) : null;
const targets = Object.entries(urls).filter(([id, v]) => shown.has(id) && (only === null || only.has(id)) && isOwnLp(v.marketing_url?.ja));

// Chrome の共通の引数。言語・UA・GA 遮断・見た目の大きさをそろえる
function chromeArgs(url, lang, extra) {
  const acceptLang = lang === 'ja' ? 'ja-JP' : 'en-US';
  return [
    '--headless=new',
    '--disable-gpu',
    '--hide-scrollbars',
    `--window-size=${W},${H}`,
    `--force-device-scale-factor=${SCALE}`,
    `--user-agent=${UA}`,
    `--lang=${acceptLang}`,
    `--accept-lang=${acceptLang}`,
    `--host-resolver-rules=${BLOCK_RULES}`,
    '--virtual-time-budget=15000', // 読み込みが落ち着くまで仮想時間で待つ
    '--no-first-run',
    '--no-default-browser-check',
    `--user-data-dir=${fs.mkdtempSync(path.join(tmp, `profile-${lang}-`))}`,
    ...extra,
    url,
  ];
}

// HTTP ステータス（curl で見る）
async function httpStatus(url) {
  try {
    return Number((await run('curl', ['-sL', '-o', '/dev/null', '-w', '%{http_code}', '--max-time', '20', url])).stdout.trim());
  } catch {
    return 0;
  }
}

// 本文を取って「見つかりません」の文言が無いか見る（200 を返しても消したページのことがある）
async function pageText(url, lang) {
  let dom = '';
  try {
    dom = (await run(CHROME, chromeArgs(url, lang, ['--dump-dom']), { maxBuffer: 64 * 1024 * 1024, timeout: 90000 })).stdout;
  } catch (e) {
    dom = e.stdout ? String(e.stdout) : '';
  }
  return dom.replace(/<script[\s\S]*?<\/script>/gi, '').replace(/<style[\s\S]*?<\/style>/gi, '').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();
}

// Chrome の headless は窓の幅が最低 500px になり、そのままだと LP が 500 幅で組まれて右が切れる。
// そこで 390px の iframe を 500px の窓に置いて撮り、左上の 390px だけを切り出す（iPhone の幅で組まれる）。
async function shoot(url, lang, outJpg) {
  const base = path.basename(outJpg, '.jpg');
  const wrap = path.join(tmp, `${base}-wrap.html`);
  const png = path.join(tmp, `${base}.png`);
  fs.writeFileSync(wrap, `<!doctype html><meta charset="utf-8"><style>html,body{margin:0;background:#fff;overflow:hidden}iframe{border:0;display:block;width:${W}px;height:${H}px}</style><iframe src="${url}"></iframe>`);
  const args = chromeArgs(`file://${wrap}`, lang, [`--screenshot=${png}`]).map((a) => (a.startsWith('--window-size=') ? `--window-size=500,${H}` : a));
  await run(CHROME, args, { timeout: 120000 });
  // 2倍の 1000x1520 を、左上の 780x1520 に切って jpg にする（PIL）
  await run('python3', ['-c', 'from PIL import Image; import sys; Image.open(sys.argv[1]).convert("RGB").crop((0, 0, int(sys.argv[3]), int(sys.argv[4]))).save(sys.argv[2], "JPEG", quality=78)', png, outJpg, String(W * SCALE), String(H * SCALE)]);
  fs.rmSync(png, { force: true });
  fs.rmSync(wrap, { force: true });
}

async function capture([id, v]) {
  const entry = { url: { ja: v.marketing_url.ja, en: v.marketing_url.en || v.marketing_url.ja }, shots: {} };
  for (const lang of ['ja', 'en']) {
    const url = entry.url[lang];
    const status = await httpStatus(url);
    if (status >= 400 || status === 0) {
      // 登録された LP が開けない。シートはストアのスクショを出す
      console.log(`${id} ${lang} ${url} は ${status || '応答なし'}。撮らない`);
      entry.broken = true;
      break;
    }
    const text = await pageText(url, lang);
    if (text.length < 600 && /見つかりませんでした|page not found|this page (could not|couldn't) be found|404/i.test(text)) {
      console.log(`${id} ${lang} ${url} は「見つかりません」のページ。撮らない`);
      entry.broken = true;
      break;
    }
    if (text.length < 20) console.log(`${id} ${lang} ${url} は本文が空に見える。撮った絵を確かめる`);
    const file = `${id}-${lang}.jpg`;
    await shoot(url, lang, path.join(outDir, file));
    entry.shots[lang] = `/assets/images/lp/${file}`;
    console.log(`${id} ${lang} ${url} -> ${file}`);
  }
  if (entry.broken) {
    for (const f of Object.values(list[id]?.shots || {})) fs.rmSync(path.join(ROOT, f), { force: true });
    delete list[id];
  } else {
    list[id] = entry;
  }
}

const queue = [...targets];
await Promise.all(Array.from({ length: PARALLEL }, async () => {
  while (queue.length) {
    const target = queue.shift();
    try {
      await capture(target);
    } catch (e) {
      console.log(`${target[0]} 撮影に失敗: ${e.message.slice(0, 200)}`);
    }
  }
}));
fs.rmSync(tmp, { recursive: true, force: true });

// LP が無くなったアプリは一覧から外す（画像は残さない）
for (const id of Object.keys(list)) {
  if (!shown.has(id) || !urls[id] || !isOwnLp(urls[id].marketing_url?.ja)) {
    for (const f of Object.values(list[id].shots || {})) fs.rmSync(path.join(ROOT, f), { force: true });
    delete list[id];
  }
}
fs.writeFileSync(listPath, JSON.stringify(list, null, 2) + '\n');
console.log(`lp_shots.json: ${Object.keys(list).length} 本`);
