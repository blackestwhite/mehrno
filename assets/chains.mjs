// Public receive addresses only. The site does not connect to a wallet.
export const addresses = Object.freeze({
  btc: "bc1qkm2x6078jrymzyjt66eahmv54yecj5k02s93pw",
  evm: "0x9Bc7AfCFA17fE3f0e61B0e66BB14b05765F05241",
  ton: "UQAnHvU_z-p5Ez3S8YhiLqI9nnbsMK9y3kg0qnjYBZJgyPrW",
  tron: "TKzupFHZ1HfGetCzhCtCiP8EMqnr19mCJH",
  sol: "2ZXxDFi9Lax6MWUUnK5yQBcVi4t5W1XT1zgB4YfannPJ",
});

export const jetton = "EQCxE6mUtQJKFnGfaROTKOt1lZbDiiX1kCixRv7Nw2Id_sDs";
export const trc20 = "TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t";
export const splTokens = {
  USDT: {
    mint: "Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB",
    ata: "9RbtChgVWRzAm6GRHkWCYqMLPo5JzPGBSs32DFhxgXrt",
  },
  USDC: {
    mint: "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
    ata: "EpFYtrp5hrPwNkmXstwkT1UqWUnqWJvdmG7a4DVfwnx3",
  },
};

const ether = "ETH";
const explorer = (domain, path, owner) => "https://" + domain + "/" + path + "/" + owner;

function evm(id, name, chainId, native, tokens, domain, scout, rpc, note) {
  return {
    id, name, chainId, native, tokens, scout, rpc, note, key: "evm",
    assets: [native, ...Object.keys(tokens)],
    url: explorer(domain, "address", addresses.evm),
    contract: coin => tokens[coin] && explorer(domain, "token", tokens[coin]),
  };
}

export const chains = [
  {
    id: "ton", name: "TON", key: "ton", assets: ["USDT", "GRAM"],
    url: "https://tonviewer.com/" + addresses.ton,
    contract: coin => coin === "USDT" && "https://tonviewer.com/" + jetton,
    note: "برای تتر در تلگرام، شبکهٔ TON را انتخاب کنید. این نشانیِ مالک کیف است. پرداخت روی زنجیره انجام می‌شود و به نام کاربری یا پیام نیاز ندارد.",
  },
  {
    id: "tron", name: "TRON", key: "tron", assets: ["USDT", "TRX"],
    url: "https://tronscan.org/#/address/" + addresses.tron,
    contract: coin => coin === "USDT" && "https://tronscan.org/#/token20/" + trc20,
    note: "برای ارسال تتر، گزینهٔ TRC-20 روی شبکهٔ اصلی ترون را انتخاب کنید.",
  },
  {
    id: "bitcoin", name: "Bitcoin", key: "btc", assets: ["BTC"],
    url: "https://mempool.space/address/" + addresses.btc,
    note: "این نشانی برای بیت‌کوین روی زنجیرهٔ اصلی است. پرداخت لایتنینگ پشتیبانی نمی‌شود.",
  },
  evm("ethereum", "Ethereum", 1, ether, {
      USDT: "0xdac17f958d2ee523a2206206994597c13d831ec7",
      USDC: "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48",
    }, "etherscan.io", "eth.blockscout.com", "ethereum",
    "برای ارسال توکن، شبکهٔ اصلی اتریوم و استاندارد ERC-20 را انتخاب کنید."),
  evm("polygon", "Polygon PoS", 137, "POL", {
      USDT0: "0xc2132D05D31c914a87C6611C10748AEb04B58e8F",
      USDC: "0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359",
    }, "polygonscan.com", "polygon.blockscout.com", "polygon-bor",
    "در پالیگان، نسخهٔ USDT0 و توکن بومی USDC فهرست شده‌اند. قرارداد دارایی را پیش از ارسال بررسی کنید."),
  evm("base", "Base", 8453, ether, {
      USDC: "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913",
    }, "basescan.org", "base.blockscout.com", "base",
    "در شبکهٔ بیس فقط ETH و USDC بومی فهرست شده‌اند."),
  {
    id:"solana", name:"Solana", key:"sol", assets:["SOL","USDT","USDC"],
    url: "https://solscan.io/account/" + addresses.sol,
    contract: coin => splTokens[coin] && "https://solscan.io/token/" + splTokens[coin].mint,
    note: "نشانی اصلی کیف سولانا را وارد کنید. برای توکن‌های SPL از کیف پول سازگار با ایجاد حساب توکن استفاده کنید.",
  },
  evm("arb", "Arbitrum One", 42161, ether, {
      USDT0: "0xFd086bC7CD5C481DCC9C85ebE478A1C0b69FCbb9",
      USDC: "0xaf88d065e77c8cC2239327C5EDb3A432268e5831",
    }, "arbiscan.io","arbitrum.blockscout.com","arbitrum-one",
    "شبکهٔ Arbitrum One را انتخاب کنید. آدرس قرارداد نسخه‌های پل‌زده ممکن است متفاوت باشد."),
  evm("op", "OP Mainnet", 10, ether, {
      USDT0: "0x01bFF41798a0BcF287b996046Ca68b395DbC1071",
      USDC: "0x0b2C639c533813f4Aa9D7837CAf62653d097Ff85",
    }, "optimistic.etherscan.io","explorer.optimism.io","optimism",
    "شبکهٔ اصلی اپتیمیسم و قرارداد توکن انتخاب‌شده را در کیف پول بررسی کنید."),
  evm("avax", "Avalanche C-Chain", 43114, "AVAX", {
      USDT: "0x9702230a8ea53601f5cd2dc00fdbc13d4df4a8c7",
      USDC: "0xB97EF9Ef8734C71904D8002F8b6Bc66Dd9c48a6E",
    }, "snowtrace.io", null,"avalanche-c-chain",
    "روی آوالانچ، حتماً C-Chain را انتخاب کنید. نشانی‌های X و P متفاوت‌اند."),
  evm("bnb", "BNB Smart Chain", 56, "BNB", {
      "BSC-USD": "0x55d398326f99059ff775485246999027b3197955",
    }, "bscscan.com", null,"bsc",
    "توکن Binance-Peg BSC-USD روی BEP-20 جداگانه نمایش داده می‌شود. در این شبکه فقط ماندهٔ کنونی قابل مشاهده است."),
];

export const decimals = Object.freeze({
  BTC: 8, GRAM: 9, TRX: 6, SOL: 9, USDT: 6, USDT0: 6, USDC: 6,
  ETH: 18, POL: 18, BNB: 18, AVAX: 18, "BSC-USD": 18,
});
