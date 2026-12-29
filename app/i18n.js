// SPDX-License-Identifier: AGPL-3.0-only
/* Full DOM translation: every visible text node + placeholder/aria/title.
   Proper names, numbers, codes, hashes preserved. Machine/unchecked packs
   labelled in selector; Gujarati/Hindi author-native verification pending. */
(function(){
"use strict";
const PHRASES={
"download this page":{gu:"આ પેજ ડાઉનલોડ કરો",hi:"यह पृष्ठ डाउनलोड करें"},
"print / pdf":{gu:"છાપો / PDF",hi:"छापें / PDF"},
"data inside, not live":{gu:"ડેટા અંદર છે, જીવંત નથી",hi:"डेटा अंदर है, लाइव नहीं"},
"starter pack, author native language, author verification pending":{gu:"શરૂઆત પેક, લેખકની મૂળ ભાષા, લેખક ચકાસણી બાકી",hi:"आरंभ पैक, लेखक की मूल भाषा, लेखक जाँच बाकी"},
"data/sources stay in original language":{gu:"ડેટા/સ્ત્રોતો મૂળ ભાષામાં રહે છે",hi:"डेटा/स्रोत मूल भाषा में रहते हैं"},
"explain the words":{gu:"શબ્દો સમજાવો",hi:"शब्द समझाएँ"},
"no fresh item checked this month":{gu:"આ મહિને કોઈ તાજી વસ્તુ ચકાસાઈ નથી",hi:"इस महीने कोई ताज़ा वस्तु नहीं जाँची गई"},
"decisions, fresh, promises":{gu:"નિર્ણયો, તાજું, વચનો",hi:"निर्णय, ताज़ा, वचन"},
"unknown series":{gu:"અજ્ઞાત શ્રેણી",hi:"अज्ञात श्रृंखला"},
"all countries in ledger":{gu:"ખાતાવહીમાં બધા દેશો",hi:"खाते में सभी देश"},
"all continents":{gu:"બધા ખંડો",hi:"सभी महाद्वीप"},
"simple + standard":{gu:"સરળ + ધોરણ",hi:"सरल + मानक"},
"fresh this month":{gu:"આ મહિને તાજું",hi:"इस महीने ताज़ा"},
"global uncertainty, decisions and forecasts":{gu:"વૈશ્વિક અનિશ્ચિતતા, નિર્ણયો અને આગાહીઓ",hi:"वैश्विक अनिश्चितता, निर्णय और पूर्वानुमान"},
/* Full sentences in each language's own word order (subject-object-verb
   for Gujarati/Hindi/Urdu), never English order mirrored word by word. */
"how the world is moving — every decision in the checked record, connections and checked forecasts, with every claim labelled. simple on top, evidence underneath.":
 {gu:"દુનિયા કેવી રીતે આગળ વધી રહી છે — ચકાસેલા રેકોર્ડમાં દરેક નિર્ણય, જોડાણો અને ચકાસેલી આગાહીઓ, દરેક દાવા પર લેબલ સાથે. ઉપર સરળ, નીચે પુરાવા.",
  hi:"दुनिया कैसे आगे बढ़ रही है — जाँचे गए रिकॉर्ड में हर निर्णय, संबंध और जाँचे गए पूर्वानुमान, हर दावे पर लेबल के साथ। ऊपर सरल, नीचे प्रमाण।",
  ur:"دنیا کیسے آگے بڑھ رہی ہے — جانچے گئے ریکارڈ میں ہر فیصلہ، روابط اور جانچے گئے پیش گوئی، ہر دعوے پر لیبل کے ساتھ۔ اوپر سادہ، نیچے ثبوت۔"},
"simple on top.":{gu:"ઉપર સરળ.",hi:"ऊपर सरल।",ur:"اوپر سادہ۔"},
"evidence underneath.":{gu:"નીચે પુરાવા.",hi:"नीचे प्रमाण।",ur:"نیچے ثبوت۔"},
"unknown means unknown.":{gu:"અજ્ઞાત એટલે અજ્ઞાત.",hi:"अज्ञात का मतलब अज्ञात।",ur:"نامعلوم کا مطلب نامعلوم۔"},
"one page at a time, big cards, easy navigation on phone, tablet and laptop.":
 {gu:"એક સમયે એક પેજ, મોટા કાર્ડ, ફોન, ટેબ્લેટ અને લેપટોપ પર સરળ નેવિગેશન.",
  hi:"एक समय में एक पृष्ठ, बड़े कार्ड, फ़ोन, टैबलेट और लैपटॉप पर आसान नेविगेशन।",
  ur:"ایک وقت میں ایک صفحہ، بڑے کارڈ، فون، ٹیبلٹ اور لیپ ٹاپ پر آسان نیویگیشن۔"},
"the same checked data, labels, sources and unknowns as before — nothing removed, only organised into pages.":
 {gu:"પહેલાં જેવો જ ચકાસેલો ડેટા, લેબલ, સ્ત્રોતો અને અજ્ઞાત — કંઈ દૂર કર્યું નથી, ફક્ત પેજમાં ગોઠવ્યું છે.",
  hi:"पहले जैसा ही जाँचा गया डेटा, लेबल, स्रोत और अज्ञात — कुछ हटाया नहीं, केवल पृष्ठों में व्यवस्थित किया है।",
  ur:"پہلے جیسا ہی جانچا گیا ڈیٹا، لیبل، ذرائع اور نامعلوم — کچھ نہیں ہٹایا، صرف صفحات میں ترتیب دیا ہے۔"},
"independent research, not an official brunel university london project.":
 {gu:"સ્વતંત્ર સંશોધન છે; આ Brunel University London નો સત્તાવાર પ્રોજેક્ટ નથી.",
  hi:"स्वतंत्र शोध है; यह Brunel University London की आधिकारिक परियोजना नहीं है।",
  ur:"آزاد تحقیق ہے؛ یہ Brunel University London کا سرکاری منصوبہ نہیں ہے۔"},
"checked data inside only; unknown means unknown, never guessed.":
 {gu:"ફક્ત અંદરનો ચકાસેલો ડેટા; અજ્ઞાત એટલે અજ્ઞાત, ક્યારેય અનુમાન નહીં.",
  hi:"केवल अंदर का जाँचा गया डेटा; अज्ञात का मतलब अज्ञात, कभी अनुमान नहीं।",
  ur:"صرف اندر کا جانچا گیا ڈیٹا؛ نامعلوم کا مطلب نامعلوم، کبھی اندازہ نہیں۔"},
"ask in your own words and language. answers come only from inside data — or an honest unknown.":
 {gu:"તમારા પોતાના શબ્દો અને ભાષામાં પૂછો. જવાબો ફક્ત અંદરના ડેટામાંથી આવે છે — અથવા પ્રામાણિક અજ્ઞાત.",
  hi:"अपने शब्दों और भाषा में पूछें। उत्तर केवल अंदर के डेटा से आते हैं — या ईमानदार अज्ञात।",
  ur:"اپنے الفاظ اور زبان میں پوچھیں۔ جوابات صرف اندر کے ڈیٹا سے آتے ہیں — یا ایماندار نامعلوم۔"},
"answers come only from data inside this checked snapshot, each with its label and source; anything not inside is answered unknown, never guessed. no live feed, no outside search.":
 {gu:"જવાબો ફક્ત આ ચકાસેલા સ્નેપશોટની અંદરના ડેટામાંથી આવે છે, દરેક તેના લેબલ અને સ્ત્રોત સાથે; અંદર ન હોય તેનો જવાબ અજ્ઞાત, ક્યારેય અનુમાન નહીં. કોઈ લાઇવ ફીડ નહીં, કોઈ બહારની શોધ નહીં.",
  hi:"उत्तर केवल इस जाँचे गए स्नैपशॉट के अंदर के डेटा से आते हैं, हर एक अपने लेबल और स्रोत के साथ; जो अंदर नहीं है उसका उत्तर अज्ञात, कभी अनुमान नहीं। कोई लाइव फ़ीड नहीं, कोई बाहरी खोज नहीं।",
  ur:"جوابات صرف اس جانچے گئے اسنیپ شاٹ کے اندر کے ڈیٹا سے آتے ہیں، ہر ایک اپنے لیبل اور ذریعے کے ساتھ؛ جو اندر نہیں اس کا جواب نامعلوم، کبھی اندازہ نہیں۔ کوئی لائیو فیڈ نہیں، کوئی بیرونی تلاش نہیں۔"}
};
let lang="en";const orig=new WeakMap(),attrOrig=new WeakMap();
function trWord(w){
 const m=w.match(/^([^A-Za-z]*)([A-Za-z][A-Za-z'-]*)([^A-Za-z]*)$/);if(!m)return w;
 if(/^[A-Z][A-Z'-]*$/.test(m[2]))return w; // code/acronym: IN, DZ, GDP, A
 const dict=(window.KP26_DICT||{})[lang]||{};const key=m[2].toLowerCase();
 let v=dict[key];if(v===undefined&&key.endsWith("s"))v=dict[key.slice(0,-1)];
 if(v===undefined)return w; // proper name / code preserved
 return m[1]+v+m[3];
}
function trText(s,code){
 if(code)lang=code; // downloads translate in the selected language
 if(lang==="en"||!s.trim())return s;
 let out=s;
 for(const [en,map] of Object.entries(PHRASES)){
   const v=map[lang];if(v)out=out.replace(new RegExp(
     en.replace(/[.*+?^${}()|[\]\\]/g,"\\$&").replace(/\s+/g,"\\s+"),"gi"),v);
 }
 return out.split(/(\s+|\/|[-_])/).map(t=>/^\s+$/.test(t)?t:trWord(t)).join("");
}
/* Chrome owned by kp26ApplyLang (bottom/top/side nav labels, home
   heading, language note, locale date, search placeholder): it sets
   the exact pack text on every switch, so the generic walker must
   never cache that translated text as the "original" — that cache
   froze nav labels in the previous language (author phone QA). */
const MANAGED="[data-nav],#homeH,#langNote,#localeDate";
function managed(el){return !!(el&&el.closest&&el.closest(MANAGED));}
function walk(root){
 const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode:n=>{
   const p=n.parentElement;if(!p||/SCRIPT|STYLE|CODE/.test(p.tagName))return NodeFilter.FILTER_REJECT;
   if(managed(p))return NodeFilter.FILTER_REJECT;
   return n.nodeValue.trim()?NodeFilter.FILTER_ACCEPT:NodeFilter.FILTER_REJECT;}});
 const nodes=[];while(walker.nextNode())nodes.push(walker.currentNode);
 for(const n of nodes){if(!orig.has(n))orig.set(n,n.nodeValue);n.nodeValue=trText(orig.get(n));}
 root.querySelectorAll("[placeholder],[aria-label],[title]").forEach(el=>{
   if(el.id==="globalSearch")return; // placeholder set by kp26ApplyLang
   if(!attrOrig.has(el))attrOrig.set(el,{});
   const store=attrOrig.get(el);
   for(const a of ["placeholder","aria-label","title"]){
     if(el.hasAttribute(a)){if(!(a in store))store[a]=el.getAttribute(a);el.setAttribute(a,trText(store[a]));}
   }
 });
}
let busy=false;
window.KP26_TRANSLATE=function(code){
 lang=code||"en";busy=true;walk(document.body);busy=false;
};
new MutationObserver(muts=>{
 if(busy)return;
 busy=true;
 for(const m of muts){
  for(const n of m.addedNodes){
   if(n.nodeType===1)walk(n);
   else if(n.nodeType===3&&n.parentElement&&!managed(n.parentElement)){
     if(!orig.has(n))orig.set(n,n.nodeValue);
     n.nodeValue=trText(orig.get(n));
   }
  }
  /* Text changed in place by app code (status, Ask, filters): if the
     new value is not our own translation of the cached original, it
     is new source text — recache and translate it in the current
     language. Our own writes match trText(orig) and are ignored. */
  if(m.type==="characterData"&&m.target.parentElement&&
     !managed(m.target.parentElement)){
   const n=m.target;
   if(!orig.has(n)||n.nodeValue!==trText(orig.get(n))){
     orig.set(n,n.nodeValue);n.nodeValue=trText(n.nodeValue);
   }
  }
  if(m.type==="attributes"&&m.target.id!=="globalSearch"){
   const el=m.target,a=m.attributeName;
   if(!attrOrig.has(el))attrOrig.set(el,{});
   const store=attrOrig.get(el),cur=el.getAttribute(a);
   if(cur!==null&&(!(a in store)||cur!==trText(store[a]))){
     store[a]=cur;el.setAttribute(a,trText(cur));
   }
  }
 }
 busy=false;
}).observe(document.body,{childList:true,subtree:true,characterData:true,
 attributes:true,attributeFilter:["placeholder","aria-label","title"]});
window.KP26_TR_TEXT=trText;
})();
