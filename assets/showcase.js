(() => {
  const byId = id => document.getElementById(id);
  const editor = byId("editor");
  const presets = {
    story: editor.defaultValue,
    letter: "همکاران گرامی،\nخواهشمند است تا پایان وقت اداری روز چهارشنبه، دیدگاه‌های خود را دربارهٔ پیش‌نویس شیوه‌نامه به دبیرخانه اعلام کنید.",
    digits: "شمارهٔ ۱۲۸/الف، ۲۷ آذر ۱۴۰۵، ساعت ۱۰:۳۰\nمبلغ ۱٬۲۵۰٬۰۰۰ ریال با ۱۲٫۵٪ تخفیف\n۰۱۲۳۴۵۶۷۸۹   ٠١٢٣٤٥٦٧٨٩   0123456789",
    alphabet: "آ ا ب پ ت ث ج چ ح خ د ذ ر ز ژ س ش ص ض ط ظ ع غ ف ق ک گ ل م ن و ه ی\nکتابخانهٔ محله، پُرس‌وجو، تأثیر، مؤسسه و گزارش‌نویسی",
  };
  const labels = new Intl.NumberFormat("fa-IR",{maximumFractionDigits:2});
  const inputs = ["weight","size","leading","fd","pnum"].map(byId);
  const [weight,size,leading,fd,pnum] = inputs;
  const buttons = [...document.querySelectorAll("[data-preset]")];
  const mark = active => buttons.forEach(b => b.setAttribute("aria-pressed",String(b.dataset.preset===active)));

  function fit() {
    editor.style.height="auto";
    editor.style.height=Math.min(editor.scrollHeight+4, Math.max(innerHeight*0.68,310))+"px";
  }
  function apply() {
    for (const input of [weight,size,leading]) {
      const unit=input===size ? " پیکسل" : "";
      const value=labels.format(Number(input.value))+unit;
      byId("out-"+input.id).value=value;
      input.setAttribute("aria-valuetext",value);
    }
    editor.style.fontFamily=fd.checked ? '"Mehrno FD",Mehrno,serif' : "Mehrno,serif";
    editor.style.fontSize=size.value+"px";
    editor.style.fontWeight=weight.value;
    editor.style.lineHeight=leading.value;
    editor.style.fontFeatureSettings=pnum.checked ? '"pnum" 1, "tnum" 0' : '"pnum" 0, "tnum" 1';
    fit();
    document.fonts.ready.then(fit);
  }
  function reset() {
    weight.value=400;
    size.value=innerWidth<620 ? 26 : 38;
    leading.value=1.8;
    fd.checked=pnum.checked=false;
    editor.value=presets.story;
    mark("story");
    apply();
  }
  editor.addEventListener("input",()=>{mark("");fit();});
  buttons.forEach(button=>button.addEventListener("click",()=>{
    const active=button.dataset.preset;
    editor.value=presets[active];
    editor.scrollTop=0;
    mark(active);
    fit();
  }));
  inputs.forEach(input=>input.addEventListener("input",apply));
  byId("reset").addEventListener("click",reset);
  window.addEventListener("resize",fit);
  reset();
})();
