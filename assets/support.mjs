import { chains, addresses } from "./chains.mjs";
import { readNetwork, formatUnits } from "./receive.mjs";

const el = id => document.getElementById(id);
const network = el("network");
const coin = el("coin");
const copy = el("copy");
const refresh = el("refresh");
const report = el("report");
const nf = new Intl.NumberFormat("fa-IR");
const current = () => chains.find(chain => chain.id === network.value);
const selected = () => addresses[current().key];
const results = new Map();
const rows = new Map();
const badges = {incoming:"جمع واریز",balance:"ماندهٔ فعلی",unavailable:"در دسترس نیست",pending:"در حال خواندن"};
function element(tag,text) {
  const node=document.createElement(tag);
  node.textContent=text;
  return node;
}
function chooseAsset() {
  const chain=current();
  const address=selected();
  el("network-note").textContent=chain.note;
  el("pay-label").textContent=coin.value+" / "+chain.name;
  el("address").textContent=address;
  el("qr").src="assets/qr/"+chain.key+".png";
  el("qr").alt="کد نشانی دریافت "+coin.value+" روی "+chain.name;
  el("explorer").href=chain.url;
  const contract=chain.contract?.(coin.value);
  el("contract").hidden=!contract;
  if (contract) el("contract").href=contract;
  else el("contract").removeAttribute("href");
  el("copy-message").textContent="";
}
function chooseChain() {
  const preferred=coin.value;
  coin.replaceChildren(...current().assets.map(symbol=>new Option(symbol,symbol)));
  if (current().assets.includes(preferred)) coin.value=preferred;
  chooseAsset();
}
for (const chain of chains) network.add(new Option(chain.name,chain.id));
network.addEventListener("change",chooseChain);
coin.addEventListener("change",chooseAsset);
chooseChain();
copy.addEventListener("click", async ()=>{
  const address=selected();
  const route=network.value;
  try {
    await navigator.clipboard.writeText(address);
    if (network.value===route) el("copy-message").textContent="نشانی کپی شد.";
  } catch {
    const range=document.createRange();
    range.selectNodeContents(el("address"));
    const selection=window.getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
    el("copy-message").textContent="نشانی را دستی کپی کنید.";
  }
});
function makeRows() {
  for (const chain of chains) {
    for (const asset of chain.assets) {
      const tr=document.createElement("tr");
      const link=element("a",chain.name+" ↗");
      link.href=chain.url;
      link.rel="noopener noreferrer";
      link.target="_blank";
      const head=document.createElement("th");
      head.scope="row";
      head.dir="ltr";
      head.append(link);
      const ticker=element("td",asset);
      ticker.dir="ltr";
      const amount=element("td","—");
      amount.dir="ltr";
      const kind=element("td",badges.pending);
      tr.append(head,ticker,amount,kind);
      el("history").append(tr);
      rows.set(chain.id+"/"+asset,{amount,kind});
    }
  }
}
function drawResults() {
  const sums=new Map();
  let incoming=0, balances=0, missing=0;
  for (const [id,result] of results) {
    const nodes=rows.get(id);
    nodes.amount.textContent=formatUnits(result.amount,result.asset);
    nodes.kind.textContent=badges[result.kind];
    nodes.kind.dataset.kind=result.kind;
    if (result.kind==="incoming") {
      sums.set(result.asset,(sums.get(result.asset) || 0n)+result.amount);
      incoming++;
    } else if (result.kind==="balance") balances++;
    else missing++;
  }
  const done=results.size===rows.size;
  if(!done) {
    report.textContent="در حال خواندن اطلاعات شبکه‌ها، "+nf.format(results.size)+" از "+nf.format(rows.size)+" ردیف";
    return;
  }
  const time=new Date().toLocaleTimeString("fa-IR",{hour:"2-digit",minute:"2-digit"});
  report.textContent="آخرین بررسی در ساعت "+time+" · "+nf.format(incoming)+" مسیر با سابقهٔ قابل‌خواندن از "+nf.format(rows.size)+" مسیر";
  if(balances) report.textContent+=" · "+nf.format(balances)+" مسیر فقط با ماندهٔ فعلی";
  if(missing) report.textContent+=" · "+nf.format(missing)+" مسیر در دسترس نیست";
  const tiles=[];
  for(const [asset,amount] of [...sums].sort((a,b)=>a[0].localeCompare(b[0]))) {
    const tile=document.createElement("div");
    tile.append(element("span",asset),element("strong",formatUnits(amount,asset)));
    if(tile.lastElementChild.textContent.length>7) tile.lastElementChild.className="long";
    tiles.push(tile);
  }
  el("totals").replaceChildren(...tiles);
  if(!incoming) report.textContent+=". برای پیگیری، جزئیات و پیوند مرورگر هر شبکه را ببینید.";
}
let checked=false;
async function check() {
  if (refresh.disabled) return;
  checked=true;
  refresh.disabled=true;
  results.clear();
  el("totals").replaceChildren();
  for (const {amount,kind} of rows.values()) {
    amount.textContent="—";
    kind.textContent=badges.pending;
    kind.dataset.kind="pending";
  }
  drawResults();
  try {
    await Promise.all(chains.map(async (chain,index)=>{
      await new Promise(resolve=>setTimeout(resolve,index*230));
      const data=await readNetwork(chain);
      for(const row of data) results.set(chain.id+"/"+row.asset,row);
      drawResults();
    }));
  } finally {refresh.disabled=false;}
}
makeRows();
refresh.addEventListener("click",check);
el("support-ui").hidden=false;
el("fallback").hidden=true;
if ("IntersectionObserver" in window){
  const observer=new IntersectionObserver(entries=>{
    if(entries.some(entry=>entry.isIntersecting)) {
      observer.disconnect();
      if(!checked) check();
    }
  },{rootMargin:"150px"});
  observer.observe(el("support-ui"));
} else report.textContent="برای خواندن سوابق، به‌روزرسانی را انتخاب کنید.";
