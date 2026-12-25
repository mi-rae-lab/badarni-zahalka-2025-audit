/**
 * Human-readable Excel verification of Badarni-Zahalka et al. (2025).
 * Run from the repository root with the pinned CSV snapshot available.
 * node workbook/build.mjs ../workbook-replay
 * A second optional argument selects a different repository root.
 * The primary calculations use data/ only. Cross-checks alone use results/.
 */
import { Workbook, FileBlob, SpreadsheetFile } from "@oai/artifact-tool";
import fs from "node:fs/promises";
import path from "node:path";
import assert from "node:assert/strict";

const target = path.resolve(process.argv[2] || "workbook-output");
const root = path.resolve(process.argv[3] || ".");
const bookPath = path.join(target, "Independent_Verification.xlsx");
await fs.mkdir(target, {recursive: true});
const preview = process.env.AUDIT_PREVIEWS;
if (preview) await fs.mkdir(preview, {recursive: true});
const refFile = async p => fs.readFile(path.join(root, p + ".csv"), "utf8");

// The aggregate sources and reference tables used here store plain fields.
// Reject escaped CSV, ragged rows and empty measure values instead of guessing.
async function rows(file) {
  const text = (await refFile(file)).trim();
  assert(!text.includes('"'), file);
  const [header,...records] = text.split(/\r?\n/).map(row=>row.split(","));
  assert.equal(new Set(header).size,header.length);
  return records.map(row=>{
    assert.equal(row.length,header.length,file);
    return Object.fromEntries(header.map((x,i)=>[x,row[i]]));
  });
}
function number(v) {
  assert(v!=="" && v!==null && Number.isFinite(+v), String(v));
  return +v;
}
function keyed(records, key = "id") {
  const values = Object.fromEntries(records.map(r=>[r[key],r]));
  assert.equal(Object.keys(values).length,records.length);
  return values;
}
const [erp,gs,sites,tests,corr,extra] = await Promise.all(
  ["erp","groups","sites","tests","correlations","extra"].map(p=>rows("data/"+p)));
const t1=keyed(tests), reported=keyed(extra);
const x=k=>reported[k].value;
const ids=["FN","FT","FS","PN","PT","PS"];
const labels=["FCz novel","FCz target","FCz standard","Pz novel","Pz target","Pz standard"];
const gLabels=["Forward","Backward","Age","IQ estimate","Response time","Ocular","Trial retention","N1 to P2","FCz wave","Pz wave"];
const gUnits=["points","points","years","score","seconds","components","percent","µV","µV","µV"];
const gKeys=["forward","backward","age","IQ","RT","ocular","trials","early","dwaveF","dwaveP"];
assert.deepEqual(erp.map(z=>z.id+z.group),ids.flatMap(k=>[k+"CI",k+"NH"]));
assert.deepEqual(sites.map(z=>z.id),ids);
assert.deepEqual(gs.map(z=>z.id),gKeys);
assert.deepEqual(corr.map(z=>z.id),["r553","r368","r400","r512","r060","r043"]);
const names=["Summary","Guide","Demographics","Amplitude","Latency","DigitSpan","EEG",
  "Correlation","FDR","Equivalence","Covariance","Waves","Precision","Inputs","Checks"];
const w=Workbook.create({defaultFont:"Helvetica Neue"});
w.calculationSettings={...w.calculationSettings,mode:"auto"};
const S=Object.fromEntries(names.map(n=>[n,w.worksheets.add(n)]));
const c={ink:"#142C44", muted:"#40596F", dark:"#123C50", teal:"#09685F", edge:"#A4C6D3",
  band:"#DAEDEC", thin:"#F0F5F8", bg:"#F7F9FB", typed:"#FFF2CC", blue:"#194B8D",
  note:"#445D70", warning:"#8D300E", blush:"#FFE6D5"};
const font=(color=c.ink,bold=false,size=10,italic=false)=>({name:"Helvetica Neue",size,color,bold,italic});
const a=i=>String.fromCharCode(65+i);
const R=(s,p)=>s.getRange(p);
const box=(s,r,l,end)=>R(s,l+r+":"+end+r);
const nFmt=d=>d===0?"#,##0":"0."+"0".repeat(d);
const fmt=(s,p,d)=>R(s,p).setNumberFormat(typeof d==="string"?d:nFmt(d));
const errors={fill:c.blush,font:{bold:true,color:c.warning}};
const limits={};
function line(s,r,values,start=1) {
  for (const [i,v] of values.entries()) {
    if(v===null || v===undefined) continue;
    const cell=R(s,a(start+i)+r);
    if (typeof v==="string" && v.startsWith("=")) cell.formulas=[[v]];
    else cell.values=[[v]];
  }
}
function tab(name,title,widths,bottom,freeze=0) {
  const s=S[name], last=a(widths.length);
  limits[name]={last,bottom};
  s.showGridLines=false;
  s.printLayout={...s.printLayout,orientation:"landscape",fitToPage:true,fitToWidth:1,fitToHeight:0};
  const area=R(s,"A1:"+last+bottom);
  area.format.font=font();
  area.format.rowHeight=19;
  area.format.verticalAlignment="center";
  R(s,"A1:A"+bottom).format.columnWidth=2;
  widths.forEach((v,i)=>{R(s,a(i+1)+"1").format.columnWidth=v;});
  R(s,"A1").format.rowHeight=8;
  line(s,2,[title]);line(s,3,[name]);
  const heading=box(s,2,"B",last);
  heading.format.font=font(c.dark,true,14);
  heading.format.borders={bottom:{style:"thin",color:c.edge}};
  heading.format.rowHeight=27;
  R(s,"B3").format.font=font(c.teal,true);
  R(s,"A4").format.rowHeight=8;
  if(freeze) s.freezePanes.freezeRows(freeze);
  return s;
}
function section(s,r,title,last=limits[s.name].last) {
  const q=box(s,r,"B",last);
  q.format.fill=c.dark;
  q.format.font=font("#FFFFFF",true);
  q.format.rowHeight=22;
  line(s,r,["x",title],0);
  R(s,"A"+r).format.fill=c.dark;
  R(s,"A"+r).format.font=font("#174256");
  R(s,"A"+(r+1)).format.rowHeight=6;
}
function head(s,r,names,h=29) {
  const q=box(s,r,"B",a(names.length));
  q.format.fill=c.thin;
  q.format.font=font(c.dark,true);
  q.format.horizontalAlignment="center";
  q.format.wrapText=true;
  q.format.rowHeight=h;
  line(s,r,names);
}
function body(s,first,end,last,numbers="C",digits=4) {
  for(let j=first+1;j<=end;j+=2) box(s,j,"B",last).format.fill=c.bg;
  if(numbers) {
    const p=numbers+first+":"+last+end;
    R(s,p).format.horizontalAlignment="right";
    fmt(s,p,digits);
  }
}
function text(s,r,note) {
  line(s,r,[note]);
  R(s,"B"+r).format.font=font(c.note,false,10,true);
  R(s,"B"+r).format.rowHeight=21;
}
function hi(s,p) {
  const q=R(s,p);
  q.format.fill=c.band;
  q.format.font=font(c.dark,true);
}
function input(s,p,d) {
  const q=R(s,p);
  q.format.fill=c.typed;
  q.format.font=font(c.blue);
  q.format.horizontalAlignment="right";
  if(d!==undefined)fmt(s,p,d);
}
function typed(s,addr,v) {
  input(s,addr,String(v).split(".")[1]?.length || 0);
  R(s,addr).values=[[number(v)]];
}
function link(s,addr,url,label) {
  R(s,addr).formulas=[[`=HYPERLINK("${url}","${label}")`]];
  R(s,addr).format.font={...font(c.blue,true),underline:"single"};
}
function warn(s,p,expression) {
  R(s,p).conditionalFormats.addCustom("="+expression,errors);
}
function dataOK(s,r,test) {
  R(s,"L"+r).formulas=[[`=IF(IFERROR(${test},FALSE),"Ready","Review")`]];
  R(s,"L"+r).format.horizontalAlignment="right";
}
function pool(i) {
  return `((Inputs!C${i}-1)*Inputs!F${i}^2+(Inputs!D${i}-1)*Inputs!H${i}^2)/(Inputs!C${i}+Inputs!D${i}-2)`;
}
function welch(u,v,n,m) {
  return `(${u}+${v})^2/(${u}^2/(${n}-1)+${v}^2/(${m}-1))`;
}
// The beta transform retains fractional Welch degrees of freedom in Excel.
// For a two-sided Student tail I_{df/(df+t²)}(df/2,1/2), invert on that scale.
const tail=(t,df)=>`_xlfn.BETA.DIST(${df}/(${df}+(${t})^2),${df}/2,0.5,TRUE)`;
const critical=(df,q)=>`SQRT(${df}*(1/_xlfn.BETA.INV(${q},${df}/2,0.5)-1))`;
const iff=(cond,f)=>`=IF(${cond},${f},"n.a.")`;
const src=(...indexes)=>indexes.map(i=>`Inputs!$L$${i}="Ready"`);
const test=(...indexes)=>`AND(${src(...indexes).join(",")})`;
const guarded=(cond,formulas)=>formulas.map(z=>z===null ? null : iff(cond,z));
const block=(cond,s,r,name,formulas)=>line(s,r,[name,...guarded(cond,formulas)]);
const diffs=[];
function compare(key,source,python=null,ri=null) {
  diffs.push({key,source,python,ri});
}

const inp=tab("Inputs","Published summaries and sample assumptions",
 [25,14,12,12,12,12,12,12,12,12,13],90,7);
section(inp,5,"ERP cells from Tables 2 and 3 and the results on page 5");
head(inp,7,["Cell","Group","Nominal n","Mean µV","SD µV","Table ms","Table SD ms","Text ms","Text SD ms","Mean rank","Data"]);
body(inp,8,19,"L","D",2);
erp.forEach((e,i)=>{
  const r=i+8;
  line(inp,r,[e.id,e.group]);
  ["n","amp_uV","sd_uV","lat_ms","sd_ms","prose_ms","prose_sd","rank"].forEach((k,j)=>typed(inp,a(3+j)+r,e[k]));
  dataOK(inp,r,`AND(B${r}="${e.id}",C${r}="${e.group}",COUNT(D${r}:K${r})=8,D${r}>1,INT(D${r})=D${r},F${r}>0,MIN(G${r}:J${r})>0,K${r}>=1,K${r}<=3)`);
});
text(inp,20,"F and P identify FCz and Pz. N, T and S identify novel, target and standard stimuli. n is an analysis scenario.");
section(inp,21,"Behavior, preprocessing and difference waves");
head(inp,23,["Measure","CI n","NH n","CI mean","CI SD","NH mean","NH SD","Units","Source","n basis","Data"]);
body(inp,24,33,"L","C",2);
gs.forEach((e,i)=>{
  const r=i+24;
  line(inp,r,[e.id]);
  ["nCI","nNH","CI_mean","CI_sd","NH_mean","NH_sd"].forEach((k,j)=>typed(inp,a(2+j)+r,e[k]));
  line(inp,r,[gUnits[i],e.location,i<8?"Nominal":"Printed"],8);
  dataOK(inp,r,`AND(B${r}="${e.id}",COUNT(C${r}:H${r})=6,MIN(C${r}:D${r})>1,INT(C${r})=C${r},INT(D${r})=D${r},MIN(F${r},H${r})>0)`);
});
R(inp,"I24:K33").format.horizontalAlignment="center";
section(inp,35,"Group composition on page 2");
head(inp,37,["Variable","CI first","CI second","NH first","NH second","Printed χ²","Printed p","First","Second","df","Data"]);
body(inp,38,40,"L","C",2);
["sex","language","ses"].forEach((key,i)=>{
  const r=38+i;
  line(inp,r,[["Sex","Language","Socioeconomic status"][i]]);
  ["CI_first","CI_second","NH_first","NH_second","chi","p"].forEach((k,j)=>typed(inp,a(2+j)+r,x(key+"."+k)));
  line(inp,r,[["Female","Male"],["Hebrew","Arabic"],["Medium","High"]][i],8);
  typed(inp,"K"+r,x(key+".df"));
  dataOK(inp,r,`AND(COUNT(C${r}:H${r})=6,MIN(C${r}:F${r})>=0,C${r}+D${r}>0,E${r}+F${r}>0,C${r}+E${r}>0,D${r}+F${r}>0,K${r}=1)`);
});
R(inp,"I38:J40").format.horizontalAlignment="center";
section(inp,42,"Digit span from Table 1 and the results on pages 2 and 3");
head(inp,44,["Term","F","Term df","Error df","Partial η²","p label"]);
body(inp,45,49,"G","C",2);
["task","group","interaction","forward","backward"].forEach((key,i)=>{
  const r=i+45,b=t1[key];
  line(inp,r,[key]);
  ["F","df1","df2","eta"].forEach((k,j)=>typed(inp,a(2+j)+r,b[k]));
  line(inp,r,[b.p],6);
  dataOK(inp,r,`AND(COUNT(C${r}:F${r})=4,C${r}>0.01,D${r}=1,E${r}>1)`);
});
section(inp,51,"Correlation labels on pages 3, 5 and 8");
head(inp,53,["Measure","Scope","n used","r or ρ","p label","Text FDR","Caption","Method","Batch","ID","Data"]);
body(inp,54,59,"L","D",3);
corr.forEach((e,i)=>{
  const r=i+54;
  line(inp,r,[["Span and Pz target","Speech and FCz novel","Speech and Pz target","Span and speech","RT and Pz latency","RT and Pz latency"][i],["CI","Pooled","Pooled","CI?","Pooled","CI"][i]]);
  ["n_scenario","r","text_p","text_FDR","caption_FDR"].forEach((k,j)=>{if(e[k])typed(inp,a(3+j)+r,e[k]);});
  line(inp,r,[e.method.split(" ")[0],["Span","Speech","Speech","Other","Other","Other"][i],e.id],8);
  dataOK(inp,r,`AND(COUNT(D${r}:H${r})=${i===0?5:i<=2?4:3},D${r}>2,D${r}=INT(D${r}),ABS(E${r})<1,MIN(F${r}:H${r})>=0,MAX(F${r}:H${r})<=1)`);
});
R(inp,"I54:K59").format.horizontalAlignment="center";
text(inp,60,"CI? marks an uncertain subgroup. Correlation sample sizes are scenarios. Figure 5 p labels may be thresholds.");
section(inp,62,"Other printed values and their locations");
head(inp,64,["Measure","Value","Units","Location"]);
const constants=[
  ["Total age mean","age.total_mean","years","p. 9"],
  ["Total age SD","age.total_sd","years","p. 9"],
  ["Interpolation mean","interpolation.mean","channels","p. 11"],
  ["Interpolation SD","interpolation.sd","channels","p. 11"],
  ["Minimum","interpolation.low","channels","p. 11"],
  ["Maximum","interpolation.high","channels","p. 11"],
  ["Scalp count","eeg.scalp","channels","p. 11"],
  ["Average reference","eeg.rereference","channels","p. 11"],
  ["Standard","stimulus.standard_percent","percent","p. 10"],
  ["Target","stimulus.target_percent","percent","p. 10"],
  ["Novel","stimulus.novel_percent","percent","p. 10"],
  ["Standard","supplement.standard_percent","percent","Fig. 1S"],
  ["Target","supplement.target_percent","percent","Fig. 1S"],
  ["Novel","supplement.novel_percent","percent","Fig. 1S"],
  ["FCz wave df","dwaveF.df","df","p. 4"],
  ["Pz wave df","dwaveP.df","df","p. 4"],
  ["Group partial η²","digit.group_eta","ratio","p. 2"]
];
constants.forEach(([name,key,unit,page],i)=>{
  const r=i+65;
  line(inp,r,[name,null,unit,page]);
  typed(inp,"C"+r,x(key));
  dataOK(inp,r,`AND(COUNT(C${r})=1,C${r}>=0)`);
});
line(inp,64,["Site","U","p from U","p text µV","p T2 µV","Data"],6);
box(inp,64,"G","L").format.fill=c.thin;
box(inp,64,"G","L").format.font=font(c.dark,true);
box(inp,64,"G","L").format.horizontalAlignment="center";
sites.forEach((e,i)=>{
  const r=i+65;
  line(inp,r,[e.id],6);
  ["U","p_U","p_text"].forEach((k,j)=>typed(inp,a(7+j)+r,e[k]));
  line(inp,r,[e.p_table],10);
  dataOK(inp,r,`AND(COUNT(C${r})=1,C${r}>=0,COUNT(H${r}:J${r})=3,MIN(H${r}:J${r})>=0,MAX(I${r}:J${r})<=1)`);
});
line(inp,73,["T1, T2 and T3 refer to printed article tables."],6);
line(inp,74,["S2s and S4 refer to the supplement."],6);
line(inp,75,["U refers to latency. Amplitude p values are separate."],6);
line(inp,76,["Labels with an inequality are retained as text."],6);
R(inp,"G73:G76").format.font=font(c.note,false,10,true);
R(inp,"K65:K70").format.horizontalAlignment="center";
R(inp,"D65:E81").format.horizontalAlignment="center";
section(inp,83,"Primary records");
link(inp,"B85","https://doi.org/10.1038/s41598-025-24476-9","Badarni-Zahalka et al. (2025), Scientific Reports 15, 37563");
link(inp,"B86","https://pmc-oa-opendata.s3.amazonaws.com/PMC12569192.1/PMC12569192.1.pdf","Version 1 of the article, including Tables 1 to 3");
link(inp,"B87","https://pmc-oa-opendata.s3.amazonaws.com/PMC12569192.1/41598_2025_24476_MOESM1_ESM.docx","Supplement, including Figure 1S and Table 4");
text(inp,89,"Group summaries only. The workbook contains no individual records. Table and text conflicts remain separate.");
warn(inp,"L8:L81",'L8="Review"');


const mode=tab("Guide","How to verify the reported comparisons",
 [28,15,22,20,21,23],34);
section(mode,5,"Model settings");
head(mode,7,["Assumption","Input","Units","Scope","Valid range","Data"]);
const knobs=[
  ["Two-sided level",0.05,"probability","Intervals","0 < α < 0.5","AND(C8>0,C8<0.5)",2],
  ["SD and mean allowance",0.01,"µV per cell","Peak and wave","0 to 1","AND(C9>=0,C9<=1)",3],
  ["Digit display unit",0.01,"points or F","Precision","0.01","C10=0.01",2],
  ["FCz to Pz correlation",0.50,"within CI","Covariance","−1 to +1","ABS(C11)<=1",2],
  ["FCz to Pz correlation",0.50,"within NH","Covariance","−1 to +1","ABS(C12)<=1",2],
  ["BH family size",4,"tests","FDR","4 to 1000","AND(C13=INT(C13),C13>=4,C13<=1000)",0],
  ["Missing BH entries",1,"p value","FDR","0 to 1","AND(C14>=0,C14<=1)",4],
  ["Equivalence margin",2,"µV each side","Equivalence","Greater than 0","C15>0",3]
];
body(mode,8,15,"G",null);
knobs.forEach(([name,val,unit,area,range,rule,d],i)=>{
  const r=8+i;
  line(mode,r,[name,val,unit,area,range,`=IF(IFERROR(AND(COUNT(C${r})=1,${rule}),FALSE),"Ready","Review")`]);
  input(mode,"C"+r,d);
});
R(mode,"D8:G15").format.horizontalAlignment="center";
warn(mode,"G8:G15",'G8="Review"');
section(mode,17,"Working with the formulas");
[
  "Start on Summary. Its formulas link to the detailed tabs. Inputs holds the aggregate values and primary links.",
  "CI means children with cochlear implants. NH means normal hearing. Gaps use CI minus NH unless stated.",
  "Change one yellow input at a time in a copy. Keep the row order, sample definitions, scales and precision fixed.",
  "A missing or invalid input can suppress an affected block. Restore the original values to compare against the audit.",
  "Checks compares live calculations with the published audit snapshot. A changed input can legitimately trigger Review.",
  "The 2 µV margin illustrates a calculation. No independent justification for that threshold was identified.",
  "Input SDs use n minus one. Student t calculations use both tails except for the equivalence tests. F and χ² use the upper tail.",
  "The covariance and missingness scenarios are hypothetical. Missing observations are never imputed.",
  "The six matched latency pairs test 12 means and SDs against reversed group labels. They do not identify the correct file.",
  "The workbook uses Excel beta functions for fractional degrees of freedom. The repository provides exact arithmetic checks.",
  "The mixed ANOVA assumes equal group weighting for the task contrast and a common within-group covariance.",
  "One child is one sampling unit. These calculations cannot reprocess EEG, recover actual pairings or reproduce SPSS.",
  "The source dates and analysis scope are in DATA.md, SECOND_REVIEW.md and ALL_OBSERVED.md."
].forEach((t,i)=>text(mode,19+i,t));
const guide=(...a)=>a.map(n=>`Guide!$G$${n}="Ready"`);
function valid(keys,settings=[],other=[]) {
  return `IFERROR(AND(${[...src(...keys),...guide(...settings),...other].join(",")}),FALSE)`;
}

const dem=tab("Demographics","Group composition and pooled comparisons",
 [25,12,13,13,14,14,14,14,14],33);
section(dem,5,"Pearson test of independence with one degree of freedom");
head(dem,7,["First category","CI n","NH n","CI first","NH first","Pearson χ²","Printed χ²","Pearson p","Printed p"]);
body(dem,8,10,"J","C",6);
["sex","language","ses"].forEach((key,i)=>{
  const r=i+8,q=38+i;
  block(test(q),dem,r,["Female","Hebrew","Medium SES"][i],[
    `SUM(Inputs!C${q}:D${q})`,`SUM(Inputs!E${q}:F${q})`,`Inputs!C${q}`,`Inputs!E${q}`,
    `(C${r}+D${r})*(D${r}*E${r}-C${r}*F${r})^2/(C${r}*D${r}*(E${r}+F${r})*(C${r}+D${r}-E${r}-F${r}))`,
    `Inputs!G${q}`,`2*NORMSDIST(-SQRT(G${r}))`,`Inputs!H${q}`]);
  compare(key+".chi","Demographics!G"+r);compare(key+".p","Demographics!I"+r);
});
fmt(dem,"C8:F10",0);fmt(dem,"H8:H10",2);fmt(dem,"J8:J10",3);
hi(dem,"G8:G10");
section(dem,12,"Independent samples with a pooled variance");
head(dem,14,["Measure","CI n","NH n","Gap","Pooled SD","SE","Pooled t","df","Reference p"]);
body(dem,15,24,"J","C",5);
gKeys.forEach((key,i)=>{
  const q=i+24,r=i+15;
  block(test(q),dem,r,`${gLabels[i]} (${gUnits[i]==="percent"?"%":gUnits[i]})`,[
    `Inputs!C${q}`,`Inputs!D${q}`,`Inputs!E${q}-Inputs!G${q}`,`SQRT(${pool(q)})`,
    `F${r}*SQRT(1/C${r}+1/D${r})`,`E${r}/G${r}`,`C${r}+D${r}-2`,tail("H"+r,"I"+r)]);
  for (const [field,col] of [["diff","E"],["pooledT","H"],["pooledP","J"]])
    compare(key+"."+field,"Demographics!"+col+r);
});
fmt(dem,"C15:D24",0);fmt(dem,"I15:I24",0);fmt(dem,"J15:J24",7);
hi(dem,"E15:E24");
section(dem,26,"Overall age in years");
head(dem,28,["Source","n","Mean","SD"]);
body(dem,29,30,"E","C",4);
block(test(26),dem,29,"Combined groups",["C17+D17","(C17*Inputs!E26+D17*Inputs!G26)/C29",
  "SQRT(((C29-2)*F17^2+C17*D17*E17^2/C29)/(C29-1))"]);
line(dem,30,["Reported on p. 9",null,iff(test(65),"Inputs!C65"),iff(test(66),"Inputs!C66")]);
fmt(dem,"C29",0);
text(dem,32,"CI minus NH. Retention uses percentage points. Equal-variance calculations can differ from the paper’s chosen tests.");
text(dem,33,"Comparability depends on the same cohort, visit and measurement definition. SES denotes socioeconomic status.");

const amp=tab("Amplitude","Separate peaks and paired contrasts in microvolts",
 [23,12,12,12,12,12,12,12,13,13],42);
const lat=tab("Latency","Latency estimates and the group-label comparison",
 [24,12,12,12,12,12,12,12,13,13],36,7);
function responseTab(s,latency) {
  const last=latency?16:13, unit=latency?"ms":"µV";
  section(s,5,latency?"Latency differences by source":"Table 2 amplitude differences");
  head(s,7,["Condition","Gap "+unit,"CI SD² / n","NH SD² / n","SE","Welch df","Critical t","Lower","Upper","Welch p"]);
  body(s,8,last,"K","C",4);
  for(let i=0;i<=last-8;i++) {
    const prose=i>=6,idx=prose?i-3:i;
    const r=i+8,q=idx*2+8,n=q+1;
    const [m,sd]=prose?["I","J"]:latency?["G","H"]:["E","F"];
    const mu=`Inputs!${m}${q}-Inputs!${m}${n}`;
    const v=j=>`Inputs!${sd}${j}^2/Inputs!D${j}`;
    const key=(prose?"PText"+ids[idx].slice(1):ids[idx])+(latency?".lat":".amp");
    block(valid([q,n],[8]),s,r,labels[idx]+(prose?" text":latency?" table":""),[
      mu,v(q),v(n),`SQRT(D${r}+E${r})`,welch("D"+r,"E"+r,"Inputs!D"+q,"Inputs!D"+n),
      critical("G"+r,"Guide!$C$8"),`C${r}-H${r}*F${r}`,`C${r}+H${r}*F${r}`,tail("C"+r+"/F"+r,"G"+r)]);
    for(const [suffix,col] of [[".diff","C"],[".welchLo","I"],[".welchHi","J"]])compare(key+suffix,s.name+"!"+col+r);
  }
  hi(s,"C8:C"+last);
  text(s,last+1,"CI minus NH, using nominal counts and independent children. Welch intervals use the two-sided level on Guide.");
}
responseTab(amp,false);
responseTab(lat,true);
section(amp,16,"Within-site differences of separate peaks");
head(amp,18,["Contrast","CI n","NH n","Gap µV","CI SD cap","NH SD cap","SE cap","|t| floor","Min. df","p ceiling"]);
body(amp,19,26,"K","C",5);
const withinCounts=[[22,28],[23,27],[24,26],[25,25],[25,28],[24,28],[25,27],[25,28]];
withinCounts.forEach(([n,m],i)=>{
  const r=i+19,f=i<5,u=f?8:16,v=f?12:18;
  const cond=valid([u,u+1,v,v+1],[8,9],[
    `COUNT(C${r}:D${r})=2`,`MIN(C${r}:D${r})>1`,`C${r}<=Inputs!D${u}`,`D${r}<=Inputs!D${u+1}`,
    `C${r}=INT(C${r})`,`D${r}=INT(D${r})`]);
  const sd=k=>`Inputs!F${u+k}+Inputs!F${v+k}+2*Guide!$C$9`;
  line(amp,r,[f?"FCz novel − standard":"Pz target − standard",n,m,
    ...guarded(cond,[f?"C8-C10":"C12-C13",sd(0),sd(1),`SQRT(F${r}^2/C${r}+G${r}^2/D${r})`,
      `MAX(0,ABS(E${r})-4*Guide!$C$9)/H${r}`,`MIN(C${r}:D${r})-1`,tail("I"+r,"J"+r)])]);
  const tag=(f?"FCz":"Pz")+"."+n+"."+m+".";
  for (const [fld,col,k] of [["gap","E","gap"],["selimit","H","SE_ceiling"],["tlow","I","t_floor"],["pupper","K","p_ceiling"]])
    compare(tag+fld,"Amplitude!"+col+r,["within_site",i,k]);
});
input(amp,"C19:D26",0);fmt(amp,"J19:J26",0);fmt(amp,"K19:K26",7);hi(amp,"K19:K26");
text(amp,28,"Each scenario assumes the margins apply to paired children with normal differences. SD caps allow any correlation.");
text(amp,29,"The p column uses minimum df. The repository’s separate even-df rational ceiling can be larger.");

section(amp,31,"Amplitude p values from the prose, the table and an independent comparison");
head(amp,33,["Condition","Text p","Table p","Welch p","Text fits?"]);
body(amp,34,39,"F","C",4);
for(let i=0;i<6;i++) {
  const r=34+i,q=65+i,k=8+i;
  const bound=i===0;
  block(valid([q,8+2*i,9+2*i],[8]),amp,r,labels[i],[
    `Inputs!J${q}`,`Inputs!K${q}`,`K${k}`,
    bound?`IF(C${r}<VALUE(RIGHT(D${r},3))/1000,"Yes","No")`:`IF(C${r}=VALUE(RIGHT(D${r},3))/1000,"Yes","No")`]);
}
warn(amp,"F34:F39",'F34="No"');
text(amp,41,"Text fits compares the displayed p labels for the same contrast. The first Table 2 entry is a strict inequality.");
text(amp,42,"The independent Welch test uses nominal counts. Original models, transformations or corrections could yield different values.");

section(lat,18,"Pz text compared with the other group at FCz");
head(lat,20,["Pz in text","Pz mean","Pz SD","FCz group","FCz mean","FCz SD","Mean fit","SD fit","Matches","Max. |Δ|"]);
body(lat,21,26,"K","C",2);
for(let i=0;i<6;i++) {
  const r=21+i,q=14+i,k=8+(i^1);
  block(test(q,k),lat,r,`${erp[q-8].stimulus}, ${erp[q-8].group}`,[
    `Inputs!I${q}`,`Inputs!J${q}`,`Inputs!C${k}`,`Inputs!I${k}`,`Inputs!J${k}`,
    `IF(C${r}=F${r},1,0)`,`IF(D${r}=G${r},1,0)`,`H${r}+I${r}`,`MAX(ABS(C${r}-F${r}),ABS(D${r}-G${r}))`]);
}
fmt(lat,"H21:J26",0);hi(lat,"J21:J26");
line(lat,27,["Values matching",null,null,null,null,null,null,null,'=IF(COUNT(J21:J26)=6,SUM(J21:J26),"n.a.")']);
hi(lat,"B27:K27");
section(lat,29,"Pz target and the published rank test");
head(lat,31,["Condition","Printed U","Printed p","Mean U","SD of U","|z|","Normal p","With CC"]);
const u="Inputs!D16",v="Inputs!D17";
block(test(16,17,69),lat,32,"Pz target",["Inputs!H69","Inputs!I69",u+"*"+v+"/2",
  `SQRT(${u}*${v}*(${u}+${v}+1)/12)`,"ABS(C32-E32)/F32","2*NORMSDIST(-G32)","2*NORMSDIST(-MAX(0,ABS(C32-E32)-0.5)/F32)"]);
fmt(lat,"C32:I32",5);
compare("PT.lat.u0","Latency!H32");compare("PT.lat.u1","Latency!I32");
text(lat,34,"The two-sided U reference ignores ties. CC denotes a continuity correction. The original latency tests used ranks.");
text(lat,35,"A sign change in the displayed means does not establish which values entered the Mann–Whitney test.");
text(lat,36,"The match count uses the displayed precision. It cannot establish the cause of the correspondence.");

const dig=tab("DigitSpan","What group effect follows from the reported interaction?",
 [28,14,14,14,14,14,14,14],30);
section(dig,5,"Two tasks with complete observations");
head(dig,7,["Task","CI mean","NH mean","Gap","Pooled var.","F implied","F printed","Difference"]);
body(dig,8,9,"I","C",5);
const digitReady=valid([24,25,45,46,47,48,49],[],["Inputs!C24=Inputs!C25","Inputs!D24=Inputs!D25"]);
[24,25].forEach((k,i)=>{
  const r=i+8;
  block(digitReady,dig,r,gLabels[i],[`Inputs!E${k}`,`Inputs!G${k}`,`C${r}-D${r}`,pool(k),
    `E${r}^2/($C$14*F${r})`,`Inputs!C${48+i}`,`G${r}-H${r}`]);
});
section(dig,11,"Eliminate the unreported covariance");
head(dig,13,["Step","Value","Derivation"]);
body(dig,14,20,"C","C",7);
[
  ["Sample factor k","1/Inputs!C24+1/Inputs!D24","Sum the two reciprocal group sizes."],
  ["Interaction F","Inputs!C47","Use the printed interaction as a constraint on the covariance."],
  ["Difference variance","(E8-E9)^2/(C14*C15)","Square the difference of the gaps and divide by k times interaction F."],
  ["Sum variance","2*(F8+F9)-C16","Twice the sum of the pooled variances minus difference variance."],
  ["Covariance","(C17-C16)/4","Subtract difference variance from sum variance and divide by four."],
  ["Correlation","C18/SQRT(F8*F9)","Absolute values above one are incompatible with this model."],
  ["Feasibility",'IF(AND(ABS(C19)<=1,C17>0,C16>0),"Feasible","Infeasible")',"Covariance feasibility alone cannot identify the original scores."]
].forEach(([label,f,note],i)=>line(dig,14+i,[label,iff(digitReady,f),note]));
for (const [k,r] of [["diffVar",16],["sumVar",17],["cov",18]])compare("digit."+k,"DigitSpan!C"+r);
section(dig,22,"Between-group and within-task effects");
head(dig,24,["Term","F implied","F printed","Term df","Error df","Tail p","Partial η²","Printed η²p"]);
body(dig,25,26,"I","C",5);
for (const [r,key,f,q] of [[25,"group","(E8+E9)^2/(C14*C17)",46],[26,"task","(C8-C9+D8-D9)^2/(C14*C16)",45]]) {
  const ready='C20="Feasible"';
  block(ready,dig,r,key==="group"?"Group":"Task",[f,"Inputs!C"+q,"1","Inputs!C24+Inputs!D24-2",
    tail("SQRT(C"+r+")","F"+r),`C${r}/(C${r}+F${r})`,"Inputs!F"+q]);
  compare("digit."+key,"DigitSpan!C"+r);
}
hi(dig,"C25:D25");fmt(dig,"E25:F26",0);
line(dig,28,["Partial η² from group F",iff('C20="Feasible"',"D25/(D25+F25)"),"Prose η²p",iff(test(81),"Inputs!C81")]);
fmt(dig,"C28",5);
text(dig,29,"A reconstructed interaction uses the reported F as an input. It cannot independently confirm that statistic.");
text(dig,30,"Display uncertainty is tested on Precision. That calculation assumes the reported two-place values.");

const eeg=tab("EEG","Channel counts, trial proportions and component removal",
 [25,15,15,15,15,17,19],27);
section(eeg,5,"Interpolated electrodes per observation");
head(eeg,7,["Definition","Mean","SD","Minimum","Maximum","Mean excess","Range check"]);
body(eeg,8,8,"H","C",2);
block(test(67,68,69,70),eeg,8,"Published count",["Inputs!C67","Inputs!C68","Inputs!C69","Inputs!C70",
  "MAX(0,C8-F8)",'IF(AND(C8>=E8,C8<=F8),"Inside","Outside")']);
warn(eeg,"H8",'H8="Outside"');
text(eeg,9,"A common set of observations cannot have a mean above its maximum. Units and denominator need confirmation.");
section(eeg,11,"Nominal stimulus proportions");
head(eeg,13,["Source","Standard","Target","Novel","Total","Deviation","Sum check"]);
body(eeg,14,15,"H","C","0.0%");
for (let i=0;i<2;i++) {
  const q=73+3*i,r=14+i;
  block(test(q,q+1,q+2),eeg,r,i?"Supplement Fig. 1S":"Methods",
    [0,1,2].map(k=>`Inputs!C${q+k}/100`).concat([`SUM(C${r}:E${r})`,`F${r}-1`,`IF(ROUND(F${r},10)=1,"100%","Review")`]));
}
warn(eeg,"H14:H15",'H14="Review"');
section(eeg,17,"Independent integer and rank checks");
head(eeg,19,["NH ocular count","n","Mean","Lower sum","Upper sum","First integer","Any integer?"]);
body(eeg,20,20,"H","C",3);
block(test(29),eeg,20,"One count per child",["Inputs!D29","Inputs!G29","C20*(D20-0.005)",
  "C20*(D20+0.01)","ROUNDUP(E20,0)",'IF(G20<=F20,"Possible","None")']);
fmt(eeg,"C20",0);fmt(eeg,"G20",0);
text(eeg,21,"Nearest rounding and truncation jointly allow −0.005 to +0.01 around the NH mean. Block averages could be fractional.");
head(eeg,23,["Reference","Scalp n","Channels used","Rank ≤"]);
body(eeg,24,24,"E","C",0);
block(test(71,72),eeg,24,"Common average",["Inputs!C71","Inputs!C72","D24-1"]);
text(eeg,26,"If only the stated channels enter the common reference, their voltages sum to zero at each sample.");
text(eeg,27,"Removal of independent components can reduce rank further. Actual retained ranks require preprocessing logs.");

const cor=tab("Correlation","Correlation probabilities under explicit sample assumptions",
 [29,13,12,12,11,13,15,15,16],20);
section(cor,5,"Two-sided t reference for the reported coefficients");
head(cor,7,["Pair","Scope","n","r or ρ","df","t","Reference p","p label","Method"]);
body(cor,8,13,"J","D",6);
corr.forEach((e,i)=>{
  const r=8+i,q=54+i;
  block(test(q),cor,r,"=Inputs!B"+q,["Inputs!C"+q,"Inputs!D"+q,"Inputs!E"+q,`D${r}-2`,
    `E${r}*SQRT(F${r}/(1-E${r}^2))`,tail("G"+r,"F"+r),"Inputs!F"+q,"Inputs!I"+q]);
  compare(e.id+".p","Correlation!H"+r);
});
fmt(cor,"D8:D13",0);fmt(cor,"F8:F13",0);fmt(cor,"E8:E13",3);hi(cor,"H8:H13");
text(cor,15,"The t reference assumes bivariate normality for Pearson. Spearman probabilities are approximations without tie data.");
text(cor,16,"Pooled speech correlations do not determine within-group associations. RT means response time. Span means forward span.");
text(cor,17,"The speech p labels may be adjusted values or critical levels. They are not treated as raw probabilities on FDR.");
text(cor,18,"CI? marks an uncertain population assignment. Sample sizes are working assumptions, not reported pair counts.");
text(cor,19,"See the external audit for synthetic examples reproducing the pooled ranks and marginal amplitude moments.");

const bh=tab("FDR","Benjamini–Hochberg correction and the reported labels",
 [26,14,14,14,14,14,14,15,16],26);
section(bh,5,"Can the same raw test have this adjusted p?");
head(bh,7,["Pair","Raw p","Text FDR","Caption","Text ≥ raw?","Caption ≥ raw?"]);
body(bh,8,8,"G","C",4);
block(test(54),bh,8,"CI span and target",["Inputs!F54","Inputs!G54","Inputs!H54",
  'IF(D8>=C8,"Yes","No")','IF(E8>=C8,"Yes","No")']);
warn(bh,"F8:G8",'F8="No"');
text(bh,9,"A standard unweighted BH adjusted p cannot fall below its own raw p. A different test or a cutoff could explain a label.");
section(bh,11,"Illustrative families using t-reference probabilities");
head(bh,13,["Family and test","Raw p","Tests m","Filler p","Filler count","Rank","m × p / rank","Adjusted p","Cutoff"]);
body(bh,14,18,"J","C",7);
const rankSpan=valid([54],[8,13,14]);
const rankSpeech=valid([55,56],[8,13,14]);
const calcBH=(r,others)=>`MIN(1,H${r},${others.map(j=>`IF(C${j}>=C${r},H${j},1)`).join(",")})`;
const calcRank=(r,others)=>`${others.map(j=>`IF(C${j}<=C${r},F${j},0)`).join("+")}+F${r}`;
for(const [r,label,source,other] of [
  [14,"Span with Pz target","Correlation!H8",[15]],
  [15,"Other span tests","Guide!$C$14",[14]],
  [16,"Speech with FCz novel","Correlation!H9",[17,18]],
  [17,"Speech with Pz target","Correlation!H10",[16,18]],
  [18,"Other speech tests","Guide!$C$14",[16,17]]]) {
  block(r<16?rankSpan:rankSpeech,bh,r,label,[source,"Guide!$C$13","Guide!$C$14",
    r===15?"D15-1":r===18?"D18-2":"1",calcRank(r,other),`D${r}*C${r}/G${r}`,calcBH(r,other),
    `G${r}*Guide!$C$8/D${r}`]);
}
R(bh,"F13").values=[["Tests in row"]];
fmt(bh,"D14:D18",0);fmt(bh,"F14:G18",0);hi(bh,"I14:I18");
for(const [key,r] of [["r553",14],["r368",16],["r400",17]])compare(key+".bh","FDR!I"+r);
text(bh,20,"Each family has m tests. Unreported tests are assigned one shared hypothetical p. Ties use the largest tied rank.");
text(bh,21,"The adjusted value is the smallest scaled p at or above the row’s raw p, capped at one. The cutoff uses rank × α / m.");
text(bh,22,"Guide changes m, the hypothetical p and α for both families. The actual test lists and correction order are unknown.");
text(bh,23,"Adding other tests with unequal p values can give different answers. The two families shown are separate examples.");

const eq=tab("Equivalence","How wide would an equivalence margin have to be?",
 [21,12,12,13,13,14,13,14,14,15],26);
section(eq,5,"Pz target peak at three sample allocations");
head(eq,7,["Allocation","CI n","NH n","CI SD² / n","NH SD² / n","Gap µV","SE","df","Critical t","Half-width"]);
body(eq,8,10,"K","C",6);
const eqConds=[];
for(let i=0;i<3;i++){
  const r=i+8, t=i+15;
  const cond=valid([16,17],[8],["Inputs!D16>2","Inputs!D17>2"]);
  eqConds.push(cond);
  block(cond,eq,r,["Nominal","One fewer NH","One fewer CI"][i],[
    "Inputs!D16"+(i===2?"-1":""),"Inputs!D17"+(i===1?"-1":""),
    `Inputs!F16^2/C${r}`,`Inputs!F17^2/D${r}`,"Amplitude!C12",`SQRT(E${r}+F${r})`,
    welch("E"+r,"F"+r,"C"+r,"D"+r),critical("I"+r,"2*Guide!$C$8"),`J${r}*H${r}`]);
}
fmt(eq,"C8:D10",0);fmt(eq,"G8:G10",3);
section(eq,12,"Two one-sided tests using a symmetric margin in µV");
head(eq,14,["Allocation","Coverage","Lower µV","Upper µV","Required >","Margin µV","Lower p","Upper p","Larger p","Decision"]);
body(eq,15,17,"K","C",6);
for(let i=0;i<3;i++){
  const r=i+8,j=i+15;
  const lower=`(G${r}+G${j})/H${r}`, upper=`(G${j}-G${r})/H${r}`;
  const one=t=>`IF(${t}>=0,${tail(t,"I"+r)}/2,1-${tail(t,"I"+r)}/2)`;
  const both=`AND(${eqConds[i]},Guide!$G$15="Ready")`;
  line(eq,j,["=B"+r,...guarded(eqConds[i],["1-2*Guide!$C$8",`G${r}-K${r}`,`G${r}+K${r}`,`MAX(ABS(D${j}),ABS(E${j}))`]),
    ...guarded(both,["Guide!$C$15",one(lower),one(upper),`MAX(H${j}:I${j})`,`IF(J${j}<Guide!$C$8,"Inside","Unresolved")`])]);
}
fmt(eq,"C15:C17","0.0%");hi(eq,"F15:F17");
compare("PT.amp.lo90","Equivalence!D15");compare("PT.amp.hi90","Equivalence!E15");
text(eq,19,"Each one-sided probability tests the mean difference against one edge of the proposed region. Both must be below α.");
text(eq,20,"Strict equivalence requires a margin larger than the greater absolute endpoint of the interval. The default coverage is 90%.");
text(eq,21,"Change Guide C15 to explore the margin. No clinical margin was justified by the article. Inside is a numerical outcome only.");
text(eq,22,"The three rows hold the Table 2 means and sample SDs fixed. The analysis cannot determine which children contributed.");
text(eq,23,"A nonsignificant difference alone cannot establish equivalence. Figure 2c also conflicts with the printed amplitude means.");

const cv=tab("Covariance","Cross-site sensitivity to within-child correlation",
 [23,12,12,13,13,13,13,13,13,14],27);
section(cv,5,"FCz novel gap minus Pz target gap in µV");
head(cv,7,["Scenario","CI ρ","NH ρ","CI var. / n","NH var. / n","Gap","SE","df","|t|","Welch p"]);
body(cv,8,15,"K","C",6);
const ciN="Inputs!D8",nhN="Inputs!D9";
const pairConds=valid([8,9,16,17],[8],[ciN+"=Inputs!D16",nhN+"=Inputs!D17"]);
const pyDiag=(await rows("results/contrast")).filter(r=>r.first==="FN.amp" && r.second==="PT.amp");
for(const [idx,rho] of [null,-1,-.5,0,.25,.5,.8,1].entries()) {
  const r=8+idx;
  const pair=idx===0?`AND(${pairConds},Guide!$G$11="Ready",Guide!$G$12="Ready")`:pairConds;
  const component=(k,rho)=>`(Inputs!F${k}^2+Inputs!F${k+8}^2-2*${rho}*Inputs!F${k}*Inputs!F${k+8})/Inputs!D${k}`;
  const positive=`AND(${pair},SUM(E${r}:F${r})>0)`;
  line(cv,r,[idx?"Equal ρ":"Your assumptions",...(idx?[rho,`=C${r}`]:guarded(pair,["Guide!$C$11","Guide!$C$12"])),
    ...guarded(pair,[component(8,"C"+r),component(9,"D"+r),"Amplitude!C8-Amplitude!C12",`SQRT(E${r}+F${r})`]),
    ...guarded(positive,[welch("E"+r,"F"+r,ciN,nhN),`ABS(G${r})/H${r}`,tail("J"+r,"I"+r)])]);
  if([-1,0,.8,1].includes(rho)){
    const k=pyDiag.find(row=>number(row.rho)===rho);
    for(const [suffix,col,key] of [["gap","G","difference"],["se","H","SE"],["df","I","approx_df"],["p","K","approx_p"]])
      compare(`amp.${rho}.${suffix}`,"Covariance!"+col+r,number(k[key]));
  }
}
hi(cv,"B8:K8");fmt(cv,"C8:D15",2);fmt(cv,"K8:K15",8);fmt(cv,"K15","0.00E+00");
text(cv,17,"Specify CI and NH ρ separately on Guide. Rows 9 to 15 are fixed reference cases. Paired children and nominal n are assumed.");
section(cv,19,"Why the estimate stays fixed");
text(cv,21,"The group gaps are fixed by the printed means. Their difference changes precision with the covariance of the two peaks.");
text(cv,22,"Each variance contribution is (s₁² + s₂² − 2ρs₁s₂) / n. A more positive correlation generally narrows the interval.");
text(cv,23,"The table does not estimate ρ. A test at one site cannot recover the cross-site covariance. The limiting cases allow ±1.");
text(cv,24,"Individual differences may be non-normal. Missing children and the actual processing scale could change the inputs.");

const wave=tab("Waves","Difference waves using all available observations",
 [23,12,12,13,13,13,13,13,14,14],31);
section(wave,5,"Group contributions to an upper bound on the estimated variance");
head(wave,7,["Count model","Group","FCz n","Pz m","Both k","FCz SD cap","Pz SD cap","a² / n","b² / m","Total cap"]);
body(wave,8,11,"K","D",6);
const waveCounts=valid([32,33,79,80],[9],["Inputs!C32>2","Inputs!D32>2","Inputs!D33=Inputs!D32+1",
  "Inputs!C32=Inputs!C33","Inputs!C32+Inputs!D32-2=Inputs!C79","Inputs!C33+Inputs!D33-4=Inputs!C80"]);
for(let i=0;i<4;i++) {
  const r=i+8,ci=i%2===0,alt=i>=2;
  const n=ci?"C":"D",sd=ci?"F":"H";
  block(waveCounts,wave,r,alt?"Pz minus one each":"Printed",[
    ci?'"CI"':'"NH"',`Inputs!${n}32`,`Inputs!${n}33${alt?"-1":""}`,
    ci?`E${r}`:`D${r}${alt?"-1":""}`,
    `(Inputs!${sd}32+Guide!$C$9)*SQRT((D${r}-1)/(F${r}-1))`,
    `(Inputs!${sd}33+Guide!$C$9)*SQRT((E${r}-1)/(F${r}-1))`,
    `G${r}^2/D${r}`,`H${r}^2/E${r}`,`I${r}+J${r}+2*F${r}*G${r}*H${r}/(D${r}*E${r})`]);
}
fmt(wave,"D8:F11",0);
section(wave,13,"FCz novel difference wave minus Pz target difference wave");
head(wave,15,["Count model","Gap µV","|Gap| floor","SE² cap","|t| floor","Min. df","p ceiling","Pz df","Text df","df check"]);
body(wave,16,17,"K","C",6);
for (const [r,idx,k,mode] of [[16,8,0,"printed"],[17,10,2,"alt"]]) {
  block(waveCounts,wave,r,r===16?"Printed":"Least overlap",[
    "Demographics!E23-Demographics!E24",`MAX(0,ABS(C${r})-4*Guide!$C$9)`,`K${idx}+K${idx+1}`,
    `D${r}/SQRT(E${r})`,`MIN(F${idx}:F${idx+1})-1`,tail("F"+r,"G"+r),
    `E${idx}+E${idx+1}-2`,"Inputs!C80",`IF(I${r}=J${r},"Agrees","Differs")`]);
  for(const [field,col,ref] of [["var","E","variance_ceiling"],["t","F","t_floor"],["p","H","p_ceiling"]])
    compare("obs."+mode+"."+field,"Waves!"+col+r,["all_observed",k,ref]);
}
fmt(wave,"I16:J17",0);fmt(wave,"G16:G17",0);fmt(wave,"H16:H17",7);hi(wave,"H16:H17");
warn(wave,"K16:K17",'K16="Differs"');
text(wave,19,"Both k counts the same children contributing at each site. The alternative reduces each Pz group by one and minimizes overlap.");
text(wave,20,"Paired subset SD caps a and b inflate the published SD limits by the available versus common residual degrees of freedom.");
text(wave,21,"The total cap adds 2kab / (nm). Counts must follow the stated overlap model. Guide C9 supplies uncertainty per mean and SD.");
text(wave,22,"A p ceiling above the level leaves the decision open. Assumptions include bivariate normality and outcome-independent inclusion.");
section(wave,24,"Illustrative adjustment for two exploratory tests");
head(wave,26,["Model","FCz cap","Wave cap","Bonferroni wave","Holm larger","Level"]);
body(wave,27,27,"G","C",7);
block(`AND(COUNT(Amplitude!K19:K23)=5,COUNT(H16)=1,Guide!$G$8="Ready")`,wave,27,"Printed counts",[
  "MAX(Amplitude!K19:K23)","H16","MIN(1,2*D27)","MIN(1,MAX(2*MIN(C27:D27),MAX(C27:D27)))","Guide!$C$8"]);
text(wave,29,"The FCz cap uses the largest minimum-df p across the five paired scenarios. Holm larger is the larger adjusted upper bound.");
text(wave,30,"The two-test family was chosen after seeing the results. This sheet uses the numerical minimum-df convention throughout.");

const prec=tab("Precision","Group F under rounding and truncation",
 [23,13,14,14,14,14,14,14,14],26);
section(prec,5,"Propagate the two-place display unit through the pooled digit model");
head(prec,7,["Policy","Offset low","Offset high","Var F low","Var F high","Var B low","Var B high","F int. low","F int. high"]);
body(prec,8,9,"J","C",6);
const precCond=`AND(${digitReady},Guide!$G$10="Ready",MIN(Inputs!E24:H25)>Guide!$C$10)`;
const poolBound=(r,col,row)=>`((Inputs!C${r}-1)*(Inputs!F${r}+${col}${row})^2+(Inputs!D${r}-1)*(Inputs!H${r}+${col}${row})^2)/(Inputs!C${r}+Inputs!D${r}-2)`;
for (const r of [8,9]) {
  block(precCond,prec,r,r===8?"Nearest":"Truncate",[
    r===8?"-Guide!$C$10/2":"0",r===8?"Guide!$C$10/2":"Guide!$C$10",
    poolBound(24,"C",r),poolBound(24,"D",r),poolBound(25,"C",r),poolBound(25,"D",r),
    `DigitSpan!C15+C${r}`,`DigitSpan!C15+D${r}`]);
}
section(prec,11,"Square the sum and difference of the two mean gaps");
head(prec,13,["Policy","Sum of gaps","Gap diff.","Slack","Sum² low","Sum² high","Diff² low","Diff² high"]);
body(prec,14,15,"I","C",6);
for (const r of [14,15]) {
  block(precCond,prec,r,`=B${r-6}`,[
    "DigitSpan!E8+DigitSpan!E9","DigitSpan!E8-DigitSpan!E9","2*Guide!$C$10",
    `MAX(0,ABS(C${r})-E${r})^2`,`(ABS(C${r})+E${r})^2`,
    `MAX(0,ABS(D${r})-E${r})^2`,`(ABS(D${r})+E${r})^2`]);
}
section(prec,17,"Implied group F and the printed group statistic");
head(prec,19,["Policy","Var diff. low","Var diff. high","Var sum low","Var sum high","F low","F high","Printed F","Overlap"]);
body(prec,20,21,"J","C",7);
for (const r of [20,21]) {
  const i=r-12,j=r-6;
  const safe=`AND(${precCond},E${r}>0)`;
  line(prec,r,[`=B${i}`,...guarded(precCond,[
    `H${j}/(DigitSpan!C14*J${i})`,`I${j}/(DigitSpan!C14*I${i})`,
    `2*(E${i}+G${i})-D${r}`,`2*(F${i}+H${i})-C${r}`]),
    ...guarded(safe,[`F${j}/(DigitSpan!C14*F${r})`,`G${j}/(DigitSpan!C14*E${r})`,
      "Inputs!C46",`IF(OR(H${r}<I${r}+C${i},G${r}>I${r}+D${i}),"Excluded","Open")`])]);
}
hi(prec,"G20:H21");warn(prec,"J20:J21",'J20="Excluded"');
text(prec,23,"F and B identify forward and backward tasks. F int. is the interaction statistic. Gaps use the displayed means.");
text(prec,24,"All digit inputs are positive with two decimal places. The full display interval of the reported group F enters Overlap.");
text(prec,25,"The endpoints shown use floating arithmetic. See results/enclosures.csv for exact rational checks with outward rounding.");
text(prec,26,"Open would mean the ranges intersect. An intersection cannot establish joint compatibility.");

const sum=tab("Summary","P3 responses in children with cochlear implants",
  [29,15,15,14,54],28);
sum.tabColor=c.teal;mode.tabColor=c.edge;
section(sum,5,"Results from the published summaries");
head(sum,7,["Measure","Claim","Result","Units","What to check"]);
body(sum,8,22,"F","D",4);
const headlines=[
 ["FCz novel amplitude","A1","Amplitude!C8","µV","Table 2 comparison at the nominal counts.",3],
 ["Pz target amplitude","A5","Amplitude!C12","µV","Figure 2c and the table disagree on the means.",3],
 ["Pz target latency, table","L5","Latency!C12","ms","Use Table 3 means in the stated group order.",2],
 ["Pz target latency, text","L5","Latency!C15","ms","Use page 5 means in the stated group order.",2],
 ["Reversed group matches","L5","Latency!J27","of 12","Compare Pz text with reversed FCz groups.",0],
 ["Digit span group F","B4","DigitSpan!C25","F statistic","Assume complete pairs and the printed interaction.",5],
 ["Sex distribution","D7","Demographics!G8","χ²","Uncorrected Pearson statistic from printed counts.",7],
 ["Interpolation excess","E3","EEG!G8","channels","Mean above the reported upper limit, if positive.",2],
 ["Span and target","C3","Correlation!H8","p","Pearson reference with the stated pair count.",6],
 ["Span and target","C3","FDR!I14","BH p","Hypothetical family with common filler probabilities.",6],
 ["Pz margin must exceed","Q2","Equivalence!F15","µV","Necessary half-width at the nominal counts.",5],
 ["Raw peak contrast","Q1","Covariance!K8","p","Unadjusted Welch reference under the chosen ρ.",6],
 ["FCz relative to standard","Q4","Amplitude!E23","µV","Separate peak gap across paired summaries.",3],
 ["All waves, printed counts","W4","Waves!H16","p ceiling","Independent normal groups and fixed overlap.",7],
 ["All waves, fewer pairs","W4","Waves!H17","p ceiling","Pz counts reduced by one in each group.",7]
];
headlines.forEach(([name,id,cell,unit,reading,d],i)=>{
  const r=i+8;
  line(sum,r,[name,id,"="+cell,unit,reading]);
  fmt(sum,"D"+r,d);
});
hi(sum,"D8:D22");warn(sum,"D8:D22",'D8="n.a."');
R(sum,"E8:E22").format.horizontalAlignment="center";
R(sum,"F8:F22").format.horizontalAlignment="left";
R(sum,"C8:C22").format.horizontalAlignment="center";
R(sum,"F8:F22").format.wrapText=true;R(sum,"B8:F22").format.rowHeight=27;
text(sum,24,"Badarni-Zahalka et al. (2025). Group gaps are cochlear implant minus normal hearing. Claim IDs refer to claims.csv.");
text(sum,25,"Check the two latency sources before interpreting direction. Non-detection at Pz alone cannot establish preservation.");
text(sum,26,"Guide holds the assumptions. Inputs contains the source summaries. Checks compares live results with Python and R.");
text(sum,27,"Calculations use aggregates. Conditional model results depend on inclusion rules and unreported within-child covariance.");

// This terminal reconciliation is the only block that imports external results.
const py=keyed(await rows("results/python"),"key");
const rs=keyed(await rows("results/r"),"key");
const rr=keyed(await rows("results/independent"),"key");
const other={within_site:await rows("results/within_site"),all_observed:await rows("results/all_observed")};
const end=7+diffs.length;
const ch=tab("Checks","Numerical agreement with the audit snapshot",
  [27,19,19,19,16,13,25],end+6,7);
section(ch,5,"Independent implementations of shared quantities");
head(ch,7,["Result key","Live Excel","Python","R","Max. error","Status","Excel source"]);
body(ch,8,end,"H","C",9);
assert.equal(new Set(diffs.map(d=>d.key)).size,diffs.length);
const tolerance=end+3;
const absTol=0.000001;
for(const [i,d] of diffs.entries()) {
  const r=8+i, key=d.key;
  const python=d.python===null?number(py[key].value):typeof d.python==="number"?d.python:
    number(other[d.python[0]][d.python[1]][d.python[2]]);
  const Rvalue=number((rs[key] || rr[key]).value);
  assert(Math.abs(python-Rvalue)<1e-7,key);
  line(ch,r,[key,"="+d.source,python,Rvalue,
    iff(`COUNT(C${r}:E${r})=3`,`MAX(ABS(C${r}-D${r}),ABS(C${r}-E${r}))`),
    `=IF(AND(COUNT(F${r})=1,F${r}<=$C$${tolerance}),"Match","Review")`,d.source]);
}
R(ch,"G8:G"+end).format.horizontalAlignment="center";
R(ch,"H8:H"+end).format.horizontalAlignment="left";
fmt(ch,"F8:F"+end,"0.00E+00");
fmt(ch,"C8:E"+end,"0.00000000");
fmt(ch,"C"+(8+diffs.findIndex(d=>d.key==="amp.1.p"))+":E"+(8+diffs.findIndex(d=>d.key==="amp.1.p")),"0.000E+00");
warn(ch,"G8:G"+end,'G8="Review"');
line(ch,tolerance,["Absolute tolerance",absTol,"Rows to review",`=COUNTIF(G8:G${end},"Review")`,"Rows tested",`=ROWS(G8:G${end})`]);
hi(ch,"B"+tolerance+":G"+tolerance);fmt(ch,"C"+tolerance,"0.00E+00");
text(ch,end+4,"Results remain fixed in columns D and E. Editing a source or setting changes the live result and may trigger Review.");
text(ch,end+5,"Check numerical agreement only at baseline. A match does not establish the original analysis choices or case counts.");
text(ch,end+6,"Reference keys and source files are described in WORKBOOK.md. The tolerance is absolute in the units of each row.");

w.recalculate();
console.log((await w.inspect({kind:"table",range:"Summary!B7:E22",include:"values,formulas",
  tableMaxRows:16,tableMaxCols:4,maxChars:1700})).ndjson);
console.log((await w.inspect({kind:"match",searchTerm:"#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!",
  options:{useRegex:true,maxResults:10},maxChars:550,summary:"Formula scan"})).ndjson);
const out=await SpreadsheetFile.exportXlsx(w);
await out.save(bookPath);
const re=await SpreadsheetFile.importXlsx(await FileBlob.load(bookPath));
re.recalculate();
const cell=address=>{
  const [sheet,p]=address.split("!");
  return re.worksheets.getItem(sheet).getRange(p);
};
const val=address=>cell(address).values[0][0];
for(const [i,name] of names.entries()){
  const sheet=re.worksheets.getItemAt(i);
  assert.equal(sheet.name,name);
  assert.equal(val(name+"!B3"),name);
  const {last,bottom}=limits[name];
  const rng="A1:"+last+bottom;
  const grid=sheet.getRange(rng).values;
  const original=S[name].getRange(rng).formulas;
  const restored=sheet.getRange(rng).formulas;
  for(let y=0;y<grid.length;y++)for(let z=0;z<grid[y].length;z++){
    const k=name+"!"+a(z)+(y+1);
    if(original[y][z]) assert(restored[y][z],k);
    const q=grid[y][z];
    if(typeof q==="string"&&/^#(REF!|VALUE!|NUM!|DIV|N\/A|NAME|NULL!)/.test(q))assert.fail([k,q,restored[y][z]].join(" "));
  }
  if(preview){
    const limit=name==="Inputs"?34:name==="Checks"?26:bottom;
    for(let start=1;start<=bottom;start+=limit){
      if(name==="Checks"&&start!==1&&start+limit<=bottom) continue;
      const range="A"+start+":"+last+Math.min(bottom,start+limit-1);
      const pic=await re.render({sheetName:name,range,scale:1,format:"png"});
      await fs.writeFile(path.join(preview,name+"-"+start+".png"),new Uint8Array(await pic.arrayBuffer()));
    }
  }
}
const checkGrid=cell("Checks!B8:G"+end).values;
const missed=checkGrid.filter(z=>z[5]!=="Match");
console.log("Agreement rows",checkGrid.length,"requiring review",missed.length,JSON.stringify(missed.slice(0,10)));
console.log("Maximum error",Math.max(...checkGrid.map(z=>z[4])));
assert.equal(missed.length,0);
assert.equal(val("Checks!E"+tolerance),0);
assert.equal(val("Latency!J27"),12);
assert.equal(val("Precision!J20"),"Excluded");
assert.equal(val("Precision!J21"),"Excluded");
assert.equal(val("Amplitude!F34"),"No");
assert.equal(val("Amplitude!F35"),"Yes");
assert.equal(val("EEG!H8"),"Outside");
assert.equal(val("EEG!H14"),"100%");
assert.equal(val("EEG!H15"),"Review");
assert.equal(val("FDR!F8"),"No");
assert.equal(val("Waves!K16"),"Differs");
assert.equal(val("Waves!K17"),"Agrees");

// Mutation tests operate only on the reopened copy in memory.
function challenge(addr,value,spot,valid) {
  const before=val(addr),base=val(spot);
  cell(addr).values=[[value]];
  re.recalculate();
  const actual=val(spot);
  console.log("Test",addr,value,"=>",spot,actual);
  assert(valid(actual),spot);
  cell(addr).values=[[before]];
  re.recalculate();
  assert.equal(val(spot),base,spot);
}
challenge("Inputs!D8","bad","Summary!D8",q=>q==="n.a.");
challenge("Inputs!E8",null,"Summary!D8",q=>q==="n.a.");
challenge("Inputs!E8",0,"Summary!D8",q=>Math.abs(q+10.55)<1e-9);
challenge("Inputs!E8",7.4,"Summary!D8",q=>Math.abs(q+3.15)<1e-9);
challenge("Inputs!I16",500,"Summary!D12",q=>q===11);
challenge("Inputs!C47",11,"Summary!D13",q=>q>11&&q<11.56);
challenge("Guide!C15",4.2,"Equivalence!K15",q=>q==="Inside");
challenge("Guide!C11","bad","Summary!D19",q=>q==="n.a.");
challenge("Guide!C11",null,"Summary!D19",q=>q==="n.a.");
challenge("Guide!C11",1.2,"Summary!D19",q=>q==="n.a.");
challenge("Guide!C11",0,"Summary!D19",q=>q>0.1&&q<0.3);
challenge("Guide!C14",0,"FDR!I14",q=>Math.abs(q-0.0041425632)<1e-6);
console.log("Reopened baseline and all in-memory challenges passed.");
