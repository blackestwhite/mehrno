// Run with Node 22+. These are synthetic data fixtures. No network calls.
import assert from "node:assert/strict";
import { test } from "node:test";
import { chains, addresses, jetton, trc20, splTokens } from "../assets/chains.mjs";
import { readNetwork, formatUnits } from "../assets/receive.mjs";

const chain = name => chains.find(c=>c.id===name);
async function read(id, handler) {
  const prior=globalThis.fetch;
  try {
    globalThis.fetch=async (url,options)=>{
      const obj=handler(String(url),options?.body ? JSON.parse(options.body) : null);
      return new Response(JSON.stringify(obj));
    };
    return await readNetwork(chain(id));
  } finally {globalThis.fetch=prior;}
}
test("11 mainnets, 27 choices with a receive address on each",()=>{
  assert.equal(chains.length,11);
  assert.equal(new Set(chains.map(c=>c.id)).size,11);
  assert.equal(chains.reduce((n,c)=>n+c.assets.length,0),27);
  for (const c of chains){
    assert.ok(c.url.endsWith(addresses[c.key]));
    for (const asset of c.assets) assert.equal(formatUnits(0n,asset),"0");
    if (c.tokens) for(const contract of Object.values(c.tokens)) assert.match(contract,/^0x[a-f0-9]{40}$/i);
  }
  assert.equal(formatUnits(1n,"ETH"),"0.000000000000000001");
  assert.equal(formatUnits(1250500n,"USDT"),"1.2505");
  assert.equal(formatUnits(123456789012345678901234n,"ETH"),"123456.789012345678901234");
  assert.equal(formatUnits(null,"BTC"),"—");
});
test("confirmed BTC excludes own change and unconfirmed receipts",async()=>{
  const put=(txid,from,value,confirmed=true)=>({txid,vin:[{prevout:{scriptpubkey_address:from}}],vout:[{value,scriptpubkey_address:addresses.btc}],status:{confirmed}});
  const r=await read("bitcoin",url=>url.includes("/txs/chain") ?
    [put("a","other",318),put("b",addresses.btc,9032),put("c","other",413,false)] :
    {address:addresses.btc,chain_stats:{spent_txo_count:1,tx_count:2}});
  assert.equal(r[0].amount,318n);
});
test("EVM successful incoming only, exact issuer, cross-page deduplication",async()=>{
  const c=chain("polygon");
  const owner={hash:addresses.evm.toLowerCase()};
  const tx={hash:"a",block_number:9,status:"ok",value:"10000000000000000001",to:owner,from:{hash:"other"}};
  const move={transaction_hash:"b",block_number:9,log_index:2,token:{address_hash:c.tokens.USDT0},total:{value:"8000000"},to:owner,from:tx.from};
  const r=await read("polygon",url=>{
    if(url.includes("token-transfers")) return {items:[move,{...move,log_index:3,token:{address_hash:"fake"}}],next_page_params:null};
    if(url.includes("cursor=2")) return {items:[tx,{...tx,hash:"c",value:"2"}],next_page_params:null};
    return {items:[tx,{...tx,status:"error",hash:"err"},{...tx,from:owner,hash:"self"}],next_page_params:{cursor:2}};
  });
  assert.deepEqual(r.map(e=>e.amount),[10000000000000000003n,8000000n,0n]);
});
test("TON permits first funding of an uninitialised wallet and filters notifications",async()=>{
  const source="0:"+"1".repeat(64);
  const x={hash:"t1",orig_status:"uninit",description:{aborted:true},in_msg:{destination:addresses.ton,source,value:"300000000"}};
  const transfer={transaction_hash:"z",transaction_aborted:false,source,destination:addresses.ton,amount:"10025000",jetton_master:jetton};
  const r=await read("ton",url=>url.includes("jetton/transfers") ?
    {jetton_transfers:[transfer,{...transfer,transaction_hash:"y",jetton_master:source},{...transfer,transaction_hash:"x",transaction_aborted:true}]} :
    {transactions:[x,{...x,hash:"t2",in_msg:{...x.in_msg,opcode:"0x7362d09c"}},{...x,hash:"t3",in_msg:{...x.in_msg,bounced:true}}]});
  assert.deepEqual(r.map(t=>t.amount),[10025000n,300000000n]);
});
test("TRON accepts matching TRC-20 deposits and excludes failed transfers",async()=>{
  const record={type:"Transfer",from:"elsewhere",to:addresses.tron,value:"1450000",token_info:{address:trc20}};
  const r=await read("tron",url=>({success:true,meta:{},data:url.includes("trc20") ?
    [record,{...record,token_info:{address:"other"}}] : [{txID:"a",ret:[{contractRet:"FAILED"}]}]}));
  assert.deepEqual(r.map(t=>t.amount),[1450000n,0n]);
});
test("Solana uses standard associated token accounts and positive changes",async()=>{
  const coin=splTokens.USDT;
  const balance=amount=>({accountIndex:0,mint:coin.mint,owner:addresses.sol,uiTokenAmount:{amount}});
  const r=await read("solana",(_url,body)=>{
    if (body.method==="getSignaturesForAddress") return {id:1,result:body.params[0]===coin.ata?[{signature:"a"}]:[]};
    return {id:1,result:{meta:{err:null,preTokenBalances:[balance("240")],postTokenBalances:[balance("5210")]},
        transaction:{message:{accountKeys:[{pubkey:coin.ata}]}}}};
  });
  assert.deepEqual(r.map(t=>t.amount),[0n,4970n,0n]);
});
test("unavailable history never silently becomes zero",async()=>{
  for (const id of ["bitcoin","ethereum","solana","ton","avax"]) {
    const r=await read(id,()=>({error:"offline"}));
    assert.ok(r.every(t=>t.kind==="unavailable" && t.amount===null));
  }
});
test("BSC response is a balance only and wrong chain is rejected",async()=>{
  const r=await read("bnb",(_url,b)=>({id:1,result:b.method==="eth_chainId"?"0x38":"0x1"}));
  assert.ok(r.every(t=>t.kind==="balance" && t.amount===1n));
  const other=await read("bnb",()=>({id:1,result:"0x1"}));
  assert.ok(other.every(t=>t.kind==="unavailable"));
});
