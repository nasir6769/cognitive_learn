# CognitiveLearn DSA – Personal coding tutor

A simple student-only local app, based on the final CognitiveLearn DSA architecture presentation. It is intentionally a simple local coding tutor with separate student accounts, not a hardened public service.

## Launch (Mac)
Open the folder in VS Code and run:

    ./start.command

Visit http://127.0.0.1:8029 (Swagger /docs). Ctrl+C stops your foreground app; ./stop-db.command stops only this demo's private PostgreSQL cluster. Set COGNITIVE_SQLITE=1 for the portable SQLite database. No cloud deployment or paid API key is needed. If the local Qwen2.5:1.5b model is already installed, the launcher starts Ollama on loopback.

## Student workflow
- Register with a name, email and password, then sign in. Tick the optional save-progress checkbox during registration (or enable analytics in the workspace) to record your own history. Sign out before another student uses the same browser.
- Practice: select a question, edit the supplied C++ function body, Run sample or Submit. The real compiler and sandbox execute deterministic tests.
- Feedback: the coach explains observed errors, structural issues, optimization target, actual timings, prioritized concepts and a concrete improvement plan.
- Correct but inefficient: improve the same solution and practice the suggested foundations. Target-aligned: advance to a tougher question. At the highest available difficulty, another advanced topic is suggested rather than claiming it is harder.
- Question analysis: select a question and any saved attempt to view the exact submitted code, its verdict and coaching, or download that attempt's detailed question PDF. The redundant separate evidence card is not shown.
- Learning profile: view topic-wise performance, seven evidence-based indicators, target alignment, personalized plan and overall PDF. Learning analytics is optional; enable it to keep personal attempt history.

## Demo
1. Create your student account, then enable analytics. Arrays > Two Sum > Load buggy example > Submit: same-index mistake.
2. Change j=i to j=i+1: correctness can pass, but the coach explains why nested enumeration has quadratic worst-case behavior.
3. Use unordered_map to find the earlier complement before inserting the current value. The reference target is expected O(n) time and O(n) space, and larger no-match scaling checks run at n=128,1024,4096.
4. When the target-aligned approach passes, try the suggested Subarray Sum Equals K, then Longest Distinct Subarray.
5. Download question PDF from the verdict or Question analysis. Download overall profile PDF from Learning profile.

## Implementation
- src.jsx/style.css: React + Vite UI, code editor, adaptive coach and personal reports.
- bank.py: 40 core tasks (8 per topic) + 4 transfer/delayed tasks + 10 advanced challenges.
- judge.py: limited C++17 body editor, fixed harness, clang compiler, macOS sandbox, deterministic case checking, actual std::chrono solve timings and larger pair checks.
- accounts.py: student registration and login; salted PBKDF2-HMAC-SHA256 passwords; random opaque session cookies (only their hashes are stored in the database), per-account consent and account-owned tables.
- main.py: FastAPI/Pydantic routes, student-scoped attempts, hints, submitted code and learning indicators using SQLAlchemy/PostgreSQL (optional SQLite).
- question_analysis.py: reviewed concept guidance, case evidence and question histories.
- coach.py: structural code review, weak-concept advice, difficulty ladder, Qwen2.5 local priority selection from validated suggestions, fallback guidance.
- report.py: downloadable PDFs generated locally without extra packages.
- test_app.py, test_question_analysis.py, test_coach.py: automated checks.
- test_accounts.py: two-account isolation, anonymous access denial, password/session and PDF/history checks.
- browser_accounts_test.mjs: current browser regression (start a separate test server on port 8041 using a synthetic database first). Older browser scripts capture pre-account regression workflows; retained for historical reference.

## Honest scope
There is no instructor/admin workflow, email verification/password reset, public deployment, arbitrary unsandboxed execution or measured real learner outcome. The judge evaluates actual code; the local language model prioritizes approved coaching but cannot alter the verdict. Submitted function bodies are saved locally only with learning analytics enabled; unsaved drafts and sample runs are not persisted. Turning analytics off clears the optional stored code and excludes the previous history. Efficiency uses actual per-question runtime and the automated target-alignment check, not a proof of mathematical optimality. Retention requires genuine delayed practice; application requires new variants. Unmeasured indicators are explicitly identified. Timings are small-input, hardware-dependent observations. Keep the project bound to localhost. The restricted function editor supports a teaching subset of C++ and is not a hostile multi-user security boundary.

All example reports and screenshots in evidence come from isolated synthetic tests, not the actual student's personal database. Original presentation and earlier project files remain separate.

## Fresh practice, saved history
Practice now starts from the starter function body whenever the page reloads, a problem is selected, or the Practice tab is re-entered. Returning to Practice never automatically loads prior code or feedback. Keep editing within the current practice session until you submit. Question Analysis is a read-only saved-submission archive with a per-question attempt selector; Learning Profile links to those histories. New consented submissions save exact source in student_sources, scoped to the signed-in account, without storing hidden test inputs. New accounts begin with their own empty history. Old anonymous records and settings are preserved in their original tables but are not exposed to any registered student or automatically assigned to the first account. Older excluded records are not silently re-enabled.

## Refreshed student workspace
The desktop workspace now places the problem and C++ editor side by side, with a compact sticky navigation bar, topic/problem progress markers and clear challenge labels. Resize the editor as needed; Tab inserts four spaces, Cmd/Ctrl + Enter submits. Smaller viewports use a single column. All previously requested reset, personal history and student-only coaching behavior remains unchanged.
The editable BIT presentation reflecting this version is saved separately as CognitiveLearn_DSA_Final_Student_Tutor.pptx. Its screenshots are from controlled synthetic local test attempts, not personal learner records.

## Professional theme
The current frontend uses a dark graphite design system with a restrained teal accent. The header has a Light/Dark switch; only the theme preference is persisted in the browser, never an unsaved practice draft. All three student screens, the code editor, coaching, profile widgets and reports retain their previous behavior. The optional light palette uses the same layout and component hierarchy. The existing presentation predates student authentication and shows earlier light-workspace screenshots. The current code adds a full-width responsive layout, sign-in/registration and private account histories.

## Local student account tables
- students: name, normalized unique email, salted password hash and per-student analytics preference.
- student_sessions: hashed opaque session token, account ID, expiry; logout revokes the session.
- student_attempts, student_sources, student_hints: composite keys include the student ID to isolate progress, code and hints. Every learning/report API requires an authenticated session; account ID comes from the session, never from submitted code or query parameters. Session cookie is HttpOnly and SameSite=Strict; Secure on HTTPS. Browser cross-origin requests are rejected.
- Authentication is local demonstration quality; add HTTPS, rate limiting, account recovery, email verification, hardened database authentication and an independently isolated untrusted-code service before internet deployment.
