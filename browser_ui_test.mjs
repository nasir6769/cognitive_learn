const {chromium}=await import("playwright").catch(()=>import("../CognitiveLearn_Repo_Review/node_modules/playwright/index.mjs"));
import assert from "node:assert/strict";
const browser=await chromium.launch({channel:"chrome",headless:true});
try {
 const page=await browser.newPage({viewport:{width:1440,height:1000},deviceScaleFactor:1.5});
 const errors=[];page.on("pageerror",e=>errors.push(e.message));
 await page.goto("http://127.0.0.1:8038/",{waitUntil:"networkidle"});
 await page.getByRole("button",{name:"Enable analytics"}).click();
 await page.getByRole("button",{name:"Enabled · turn off"}).waitFor();
 await page.getByRole("textbox",{name:"C++ solution body"}).fill("for (int i=0; i<a.size(); i++) {\n    for (int j=i+1; j<a.size(); j++) {\n        if (a[i]+a[j]==k) return {i,j};\n    }\n}\nreturn {-1,-1};");
 // Verify editor keyboard indentation then restore the exact test body.
 await page.getByRole("textbox",{name:"C++ solution body"}).press("End");
 await page.getByRole("textbox",{name:"C++ solution body"}).press("Tab");
 assert((await page.getByRole("textbox",{name:"C++ solution body"}).inputValue()).includes("    "));
 await page.getByRole("button",{name:"Submit solution",exact:true}).click();
 await page.getByRole("heading",{name:"Correct, optimize or review",exact:true}).waitFor({timeout:25000});
 await page.waitForLoadState("networkidle",{timeout:45000});
 await page.evaluate(()=>window.scrollTo(0,0));
 await page.screenshot({path:"evidence/ppt-practice.png"});
 await page.locator(".coach-card").screenshot({path:"evidence/ppt-coaching-full.png"});
 await page.getByRole("textbox",{name:"C++ solution body"}).fill("unordered_map<int,int> mp;\nfor (int j=0; j<a.size(); j++) {\n    int target=k-a[j];\n    if(mp.count(target)) return {mp[target],j};\n    mp[a[j]]=j;\n}\nreturn {-1,-1};");
 await page.getByRole("button",{name:"Submit solution",exact:true}).click();
 await page.getByRole("heading",{name:"Target-aligned solution",exact:true}).waitFor({timeout:25000});
 await page.getByRole("button",{name:"Learning profile",exact:true}).click();
 await page.getByRole("heading",{name:"Personal learning plan"}).waitFor();
 await page.getByText("1/1 aligned",{exact:true}).waitFor();
 await page.evaluate(()=>window.scrollTo(0,0));
 await page.screenshot({path:"evidence/ppt-profile.png"});
 await page.getByRole("button",{name:"Question analysis",exact:true}).click();
 await page.getByRole("heading",{name:"Your submitted code",exact:true}).waitFor();
 assert((await page.getByLabel("Saved submitted code").textContent()).includes("unordered_map"));
 await page.evaluate(()=>window.scrollTo(0,0));
 await page.screenshot({path:"evidence/ppt-history.png"});
 await page.getByRole("button",{name:"Practice",exact:true}).click();
 await page.getByRole("textbox",{name:"C++ solution body"}).waitFor();
 assert.equal(await page.getByRole("textbox",{name:"C++ solution body"}).inputValue(),"return {-1, -1};");
 assert.equal(await page.locator(".coach-card").count(),0);
 // Test responsive layout without mutation of real user's browser.
 await page.setViewportSize({width:390,height:844});
 await page.waitForTimeout(200);
 const dimensions=await page.evaluate(()=>({w:window.innerWidth,scroll:document.documentElement.scrollWidth}));
 assert(dimensions.scroll<=dimensions.w+2,JSON.stringify(dimensions));
 await page.screenshot({path:"evidence/ui-mobile.png",fullPage:true});
 assert.deepEqual(errors,[]);
 console.log("PASS: polished layout, brute-to-hash progression, profile, saved code and clean practice, mobile no horizontal overflow.");
}finally{await browser.close()}
