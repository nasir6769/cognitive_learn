const {chromium}=await import("playwright").catch(()=>import("../CognitiveLearn_Repo_Review/node_modules/playwright/index.mjs"));
import assert from "node:assert/strict";
const browser=await chromium.launch({channel:"chrome",headless:true});
try{
 const page=await browser.newPage({viewport:{width:1440,height:1000},acceptDownloads:true});
 const errors=[];page.on("pageerror",e=>errors.push(e.message));
 await page.goto("http://127.0.0.1:8036/",{waitUntil:"networkidle"});
 assert.deepEqual(await page.locator("nav button").allTextContents(),["Practice","Learning profile","Question analysis"]);
 const schema=await (await page.request.get("http://127.0.0.1:8036/openapi.json")).json();
 assert(!("/api/review" in schema.paths));assert(!("/api/history" in schema.paths));
 await page.getByRole("button",{name:"Enable analytics"}).click();
 await page.getByRole("button",{name:"Enabled · turn off"}).waitFor();
 await page.getByRole("textbox",{name:"C++ solution body"}).fill("unordered_map<int,int> mp; for(int j=0;j<a.size();j++){int target=k-a[j];if(mp.count(target))return {mp[target],j};mp[a[j]]=j;}return {-1,-1};");
 await page.getByRole("button",{name:"Submit solution",exact:true}).click();
 await page.getByRole("heading",{name:"Target-aligned solution",exact:true}).waitFor({timeout:25000});
 await page.getByRole("heading",{name:"Recommended next challenge",exact:true}).waitFor();
 await page.getByRole("link",{name:"Download question PDF"}).waitFor();
 let d=page.waitForEvent("download");await page.getByRole("link",{name:"Download question PDF"}).click();await (await d).saveAs("evidence/Student_Question_Report_Example.pdf");
 await page.screenshot({path:"evidence/student-coach.png",fullPage:true});
 await page.getByRole("button",{name:"Learning profile",exact:true}).click();
 await page.getByText("1/1 aligned",{exact:true}).waitFor();
 await page.getByRole("heading",{name:"Personal learning plan"}).waitFor();
 d=page.waitForEvent("download");await page.getByRole("link",{name:"Download overall profile PDF"}).click();await (await d).saveAs("evidence/Student_Profile_Report_Example.pdf");
 await page.screenshot({path:"evidence/student-profile.png",fullPage:true});
 assert.deepEqual(errors,[]);
 console.log("PASS: only three student tabs; retired role APIs absent; actual optimized submission, harder task, auto efficiency and PDF downloads verified.");
}finally{await browser.close()}
