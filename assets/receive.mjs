// Public, read-only accounting. A missing page, invalid response, or request
// limit must never turn a partial result into a zero or a lifetime total.
import { addresses as A, jetton, trc20, splTokens, decimals } from "./chains.mjs";

const MAX_PAGES = 20;
const delay = ms => new Promise(resolve => setTimeout(resolve, ms));
const lower = value => String(value || "").toLowerCase();
const sameEvm = address => lower(address) === lower(A.evm);
const unique = (list, key) => {
  const values = new Map();
  for (const item of list) {
    const k = key(item);
    if (!k || String(k).includes("undefined")) throw Error("Missing transfer identifier");
    values.set(k, item);
  }
  return [...values.values()];
};
const list = value => {
  if (!Array.isArray(value)) throw Error("Incomplete history");
  return value;
};
const minor = value => {
  if (typeof value === "number" && !Number.isSafeInteger(value)) throw Error("Loss of precision");
  if (!/^\d+$/.test(String(value))) throw Error("Invalid units");
  return BigInt(value);
};
const hex = value => {
  if (!/^0x[0-9a-f]+$/i.test(String(value))) throw Error("Invalid RPC value");
  return BigInt(value);
};
const row = (asset, amount, kind = "incoming") => ({ asset, amount, kind });
const unavailable = asset => row(asset, null, "unavailable");
const sum = (items, getter) => items.reduce((total, item) => total + minor(getter(item)), 0n);

export function formatUnits(value, asset) {
  if (value === null) return "—";
  const places = decimals[asset];
  const digits = value.toString().padStart(places + 1, "0");
  const part = digits.slice(-places).replace(/0+$/, "");
  return digits.slice(0, -places) + (part ? "." + part : "");
}

async function json(url, payload, retry=false) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 9500);
  let response;
  try {
    const options = {signal: controller.signal, credentials:"omit", referrerPolicy:"no-referrer"};
    if (payload) {
      options.method = "POST";
      options.headers = {"Content-Type":"application/json"};
      options.body = JSON.stringify(payload);
    }
    response = await fetch(url, options);
    if (response.status === 429 && retry) {
      clearTimeout(timer);
      await delay(5400);
      return json(url,payload,false);
    }
    if (!response.ok) throw Error("Explorer HTTP " + response.status);
    return JSON.parse(await response.text(), (key,value,context) => {
      if (typeof value === "number" && Number.isInteger(value) && !Number.isSafeInteger(value)) {
        if (context?.source) return context.source;
        throw Error("Unsafe JSON integer");
      }
      return value;
    });
  } finally {clearTimeout(timer);}
}

async function rpc(url, method, params) {
  const data = await json(url, {jsonrpc:"2.0",method,params,id:1});
  if (data.error || data.id !== 1 || data.result == null) throw Error("Incomplete RPC response");
  return data.result;
}

async function firstSuccess(...choices) {
  for (const call of choices) {
    try {return await call();} catch { /* try a separate public source */ }
  }
  throw Error("No complete public result");
}

async function bitcoinAt(root) {
  const base = root + "/address/" + A.btc;
  const data = await json(base);
  if (data.address !== A.btc) throw Error("Unknown Bitcoin address");
  const stats = data.chain_stats;
  if (minor(stats.spent_txo_count) === 0n) return minor(stats.funded_txo_sum);
  const transactions = [];
  let after = "";
  for (let page=0;page<MAX_PAGES;page++) {
    const items = list(await json(base + "/txs/chain" + after));
    transactions.push(...items);
    if (items.length < 25) {
      // Ignore the wallet's own change and unconfirmed transactions.
      const all = unique(transactions,tx=>tx.txid);
      if (BigInt(all.length) < minor(stats.tx_count)) throw Error("Incomplete BTC history");
      const outputs = all.filter(tx => tx.status?.confirmed &&
        !list(tx.vin).some(input => input.prevout?.scriptpubkey_address === A.btc))
        .flatMap(tx => list(tx.vout)).filter(output => output.scriptpubkey_address === A.btc);
      return sum(outputs, x=>x.value);
    }
    after = "/" + encodeURIComponent(items.at(-1).txid);
  }
  throw Error("BTC history exceeds the page limit");
}
async function bitcoin() {
  const amount = await firstSuccess(
    () => bitcoinAt("https://mempool.space/api"),
    () => bitcoinAt("https://blockstream.info/api"));
  return [row("BTC",amount)];
}

function tonRaw(value) {
  if (/^-?\d+:[a-f0-9]{64}$/i.test(value)) return lower(value);
  if (!/^[\w-]{48}$/.test(value)) throw Error("Invalid TON address");
  const binary=atob(value.replaceAll("-","+").replaceAll("_","/"));
  const chain=binary.charCodeAt(1);
  return (chain===255 ? -1 : chain) + ":" + [...binary.slice(2,34)].map(c=>c.charCodeAt(0).toString(16).padStart(2,"0")).join("");
}

async function tonHistory(tokens) {
  const base = "https://toncenter.com/api/v3/";
  const route = tokens ? "jetton/transfers?owner_address=" + A.ton + "&jetton_master=" + jetton + "&direction=in" :
    "transactions?account=" + A.ton;
  const history=[];
  for (let page=0;page<MAX_PAGES;page++) {
    const response=await json(base + route + "&limit=100&offset=" + (page*100) + "&sort=desc",null,true);
    const items=list(tokens ? response.jetton_transfers : response.transactions);
    history.push(...items);
    if (items.length < 100) {
      const owner=tonRaw(A.ton);
      if (tokens) {
        const transfers=unique(history, t=>t.transaction_hash).filter(t =>
          !t.transaction_aborted && t.destination && tonRaw(t.destination)===owner &&
          t.source && tonRaw(t.source)!==owner && tonRaw(t.jetton_master)===tonRaw(jetton));
        return sum(transfers, t=>t.amount);
      }
      // A non-bounceable first deposit can credit an uninitialised wallet.
      // Ignore jetton notifications, returned gas, and bounced messages.
      const transfers=unique(history,t=>t.hash).filter(t => {
        const m=t.in_msg;
        if (!m?.source || m.bounced || t.description?.bounce?.type==="ok") return false;
        if (t.description?.aborted && !(t.orig_status==="uninit" || t.orig_status==="nonexist")) return false;
        if (m.opcode!=null && ![0,"0","0x00000000","0x2167da4b"].includes(m.opcode)) return false;
        return tonRaw(m.source)!==owner && tonRaw(m.destination)===owner;
      });
      return sum(transfers,t=>t.in_msg.value);
    }
  }
  throw Error("TON history exceeds the page limit");
}

async function tonEvents(tokens) {
  const history=[];
  let before="";
  const url="https://tonapi.io/v2/accounts/"+A.ton+"/events?limit=100&subject_only=true";
  const owner=tonRaw(A.ton);
  for (let page=0;page<MAX_PAGES;page++) {
    const data=await json(url+before);
    const events=list(data.events);
    history.push(...events);
    if (!data.next_from || events.length===0) {
      const type=tokens ? "JettonTransfer" : "TonTransfer";
      const entries=unique(history,e=>e.event_id).filter(e=>!e.in_progress)
        .flatMap(e=>list(e.actions)).filter(a=>a.type===type && a.status==="ok")
        .map(a=>a[type]).filter(x=>x.recipient?.address && x.sender?.address &&
          tonRaw(x.recipient.address)===owner && tonRaw(x.sender.address)!==owner &&
          (!tokens || tonRaw(x.jetton.address)===tonRaw(jetton)));
      return sum(entries,x=>x.amount);
    }
    before="&before_lt="+encodeURIComponent(data.next_from);
  }
  throw Error("TON event limit");
}
async function ton(chain) {
  return Promise.all(chain.assets.map(async asset => {
    const tokens=asset==="USDT";
    try {return row(asset, await firstSuccess(()=>tonHistory(tokens),()=>tonEvents(tokens)));}
    catch {return unavailable(asset);}
  }));
}

async function tronHistory(tokens) {
  const suffix = tokens ? "/trc20" : "";
  const filter = tokens ? "&contract_address=" + trc20 : "";
  const url = "https://api.trongrid.io/v1/accounts/"+A.tron+"/transactions"+suffix+
     "?only_confirmed=true&only_to=true&limit=200"+filter;
  let cursor="";
  const history=[];
  for (let page=0;page<MAX_PAGES;page++) {
    const response=await json(url+cursor,null,true);
    if (response.success!==true || !response.meta) throw Error("Incomplete TRON history");
    const items=list(response.data);
    history.push(...items);
    if (!response.meta.fingerprint) {
      if (response.meta.links?.next || items.length===200) throw Error("TRON pagination missing");
      if (tokens) {
        const transfers=history.filter(t => t.type==="Transfer" && t.to===A.tron && t.from!==A.tron &&
          t.token_info?.address===trc20);
        return sum(transfers,t=>t.value);
      }
      const transfers=unique(history,t=>t.txID).filter(t=>t.ret?.[0]?.contractRet==="SUCCESS")
        .flatMap(t=>list(t.raw_data.contract)).filter(c=>c.type==="TransferContract")
        .map(c=>c.parameter.value).filter(v=>v.owner_address!==v.to_address && lower(v.to_address)===tronHex);
      return sum(transfers,t=>t.amount);
    }
    cursor="&fingerprint="+encodeURIComponent(response.meta.fingerprint);
  }
  throw Error("TRON history exceeds the page limit");
}
function tronAccount(address) {
  const alphabet="123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz";
  let value=0n;
  for (const c of address) value=value*58n+BigInt(alphabet.indexOf(c));
  return value.toString(16).slice(0,-8);
}
const tronHex=tronAccount(A.tron);
async function tron() {
  const result=[];
  // TronGrid can temporarily rate-limit two concurrent history requests.
  for (const asset of ["USDT","TRX"]) {
    if (result.length) await delay(1150);
    try {result.push(row(asset,await tronHistory(asset==="USDT")));}
    catch {result.push(unavailable(asset));}
  }
  return result;
}

async function scout(chain, tokens) {
  const base = "https://" + chain.scout + "/api/v2/addresses/" + A.evm +
    (tokens ? "/token-transfers?type=ERC-20&filter=to" : "/transactions?filter=to");
  let next="";
  const history=[];
  for (let page=0;page<MAX_PAGES;page++) {
    const data=await json(base+next);
    history.push(...list(data.items));
    if (data.next_page_params===null) {
      const incoming=history.filter(t=>sameEvm(t.to?.hash) && !sameEvm(t.from?.hash));
      if (!tokens) {
        const entries=unique(incoming.filter(t=>t.status==="ok" && t.block_number!=null),t=>t.hash);
        return [row(chain.native,sum(entries,t=>t.value))];
      }
      return Object.entries(chain.tokens).map(([asset,contract])=>{
        const transfers=unique(incoming.filter(t=>lower(t.token?.address_hash || t.token?.address)===lower(contract)
          && t.block_number!=null), t=>(t.transaction_hash || t.tx_hash)+":"+t.log_index);
        return row(asset,sum(transfers,t=>t.total.value));
      });
    }
    if (!data.next_page_params || !Object.keys(data.next_page_params).length) throw Error("Invalid cursor");
    const cursor=new URLSearchParams(data.next_page_params);
    cursor.delete("type");cursor.delete("filter");
    next="&"+cursor;
  }
  throw Error("Blockscout history exceeds the page limit");
}

async function routescan(chain,tokens) {
  const url="https://api.routescan.io/v2/network/mainnet/evm/"+chain.chainId+
    "/etherscan/api?module=account&action="+(tokens?"tokentx":"txlist")+
    "&address="+A.evm+"&sort=desc&offset=100&page=";
  const history=[];
  for (let page=1; page<=MAX_PAGES; page++) {
    const data=await json(url+page);
    if (data.status!=="1" && !/^no (?:records|transactions) found$/i.test(data.message)) throw Error("No explorer result");
    const items=list(data.result);
    history.push(...items.filter(t=>sameEvm(t.to) && !sameEvm(t.from) && t.blockNumber && t.isError!=="1"));
    if (items.length<100) {
      if (!tokens) return [row(chain.native,sum(unique(history,t=>t.hash),t=>t.value))];
      return Object.entries(chain.tokens).map(([asset,contract])=>
        row(asset,sum(history.filter(t=>lower(t.contractAddress)===lower(contract)),t=>t.value)));
    }
  }
  throw Error("Routescan history exceeds the page limit");
}

async function evm(chain) {
  let verified;
  async function balance(asset) {
    const url="https://"+chain.rpc+"-rpc.publicnode.com";
    verified ??= rpc(url,"eth_chainId",[]);
    if (hex(await verified)!==BigInt(chain.chainId)) throw Error("Unexpected RPC network");
    const data="0x70a08231"+A.evm.slice(2).padStart(64,"0");
    const value=asset===chain.native ? await rpc(url,"eth_getBalance",[A.evm,"latest"]) :
      await rpc(url,"eth_call",[{to:chain.tokens[asset],data},"latest"]);
    return row(asset,hex(value),"balance");
  }
  const groups=await Promise.all([false,true].map(async tokens=>{
    if (chain.scout) {
      try {return await scout(chain,tokens);} catch { /* balance or secondary explorer */ }
    }
    if ([1,43114].includes(chain.chainId)) {
      try {return await routescan(chain,tokens);} catch { /* explicit balances below */ }
    }
    const assets=tokens ? Object.keys(chain.tokens) : [chain.native];
    return Promise.all(assets.map(asset=>balance(asset).catch(()=>unavailable(asset))));
  }));
  return groups.flat();
}

const solCall=(method,params)=>rpc("https://solana-rpc.publicnode.com",method,params);
async function signatures(address) {
  let before;
  const history=[];
  for(let page=0;page<MAX_PAGES;page++){
    const items=list(await solCall("getSignaturesForAddress",[address,{commitment:"finalized",limit:100,before}]));
    history.push(...items.filter(t=>!t.err).map(t=>t.signature));
    if (items.length<100) return history;
    before=items.at(-1).signature;
  }
  throw Error("Solana history exceeds the page limit");
}

async function solana(chain) {
  const txs = new Map();
  async function transaction(sig) {
    if (!txs.has(sig)) {
      if (txs.size>=45) throw Error("Large history requires an indexer");
      txs.set(sig,solCall("getTransaction",[sig,{commitment:"finalized",encoding:"jsonParsed",maxSupportedTransactionVersion:0}]));
    }
    return txs.get(sig);
  }
  async function received(asset) {
    const token=splTokens[asset];
    const account=token ? token.ata : A.sol;
    const history=await signatures(account);
    let total=0n;
    for (const sig of new Set(history)) {
      const tx=await transaction(sig);
      if (!tx.meta || tx.meta.err) throw Error("Transaction unavailable");
      if (token) {
        const tokenAmounts=balances=>sum(list(balances).filter(b=>b.owner===A.sol && b.mint===token.mint &&
          tx.transaction.message.accountKeys[b.accountIndex]?.pubkey===account),b=>b.uiTokenAmount.amount);
        const delta=tokenAmounts(tx.meta.postTokenBalances)-tokenAmounts(tx.meta.preTokenBalances);
        if (delta>0n) total+=delta;
      } else {
        const transfers=[...list(tx.transaction.message.instructions),
          ...(tx.meta.innerInstructions || []).flatMap(i=>list(i.instructions))]
          .filter(i=>i.program==="system" && ["transfer","transferWithSeed"].includes(i.parsed?.type))
          .map(i=>i.parsed.info).filter(i=>i.destination===A.sol && i.source!==A.sol);
        total+=sum(transfers,i=>i.lamports);
      }
    }
    return row(asset,total);
  }
  async function balance(asset) {
    if (asset==="SOL") return row(asset,minor((await solCall("getBalance",[A.sol,{commitment:"finalized"}])).value),"balance");
    const result=await solCall("getTokenAccountsByOwner",[A.sol,{mint:splTokens[asset].mint},
      {encoding:"jsonParsed",commitment:"finalized"}]);
    return row(asset,sum(list(result.value),a=>a.account.data.parsed.info.tokenAmount.amount),"balance");
  }
  return Promise.all(chain.assets.map(asset=>firstSuccess(()=>received(asset),()=>balance(asset)).catch(()=>unavailable(asset))));
}

export async function readNetwork(chain) {
  const readers={btc:bitcoin,ton,tron,evm,sol:solana};
  try {
    const rows=await readers[chain.key](chain);
    return chain.assets.map(coin=>rows.find(r=>r.asset===coin) ?? unavailable(coin));
  } catch {
    return chain.assets.map(unavailable);
  }
}
