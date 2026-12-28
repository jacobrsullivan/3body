# Task texts given to the research agents

Copied on 25, 26 and 27 December 2026 from the coordinator's session folder
(notes/11_completeness_review.md, finding 8). Each file is the orchestration script of one
multi-agent run of this campaign: it holds, word for word, the task text every agent of that
run received, the order of the stages, and the form of the answer asked for. The last part of
a file name is the run id that `LOGBOOK.md` cites.

| File | Run id | Logbook entry | What the run did |
| --- | --- | --- | --- |
| `rf-influence-phase1-wf_f5361ba7-8c5.js` | `wf_f5361ba7-8c5` | 3 | data acquisition, background notes, design review |
| `rf-influence-phase2-wf_f55f39b9-80f.js` | `wf_f55f39b9-80f` | 4, 5 | label audit, second labeller, development experiments |
| `rf-influence-phase3-pilot-wf_3db859eb-ba2.js` | `wf_3db859eb-ba2` | 5 | twist scores and the pilot |
| `rf-influence-freeze-prep-wf_7c65610f-dac.js` | `wf_7c65610f-dac` | 6 | the frozen pipeline and its checks |
| `rf-influence-report-part-a-wf_cacb1aaf-185.js` | `wf_cacb1aaf-185` | 6 | development-phase report and its fact-check |
| `rf-influence-opening1-verify-wf_ef384155-d16.js` | `wf_ef384155-d16` | 8 | recomputation, re-measurement and diagnosis of opening 1 |
| `rf-influence-replication-prep-wf_2b6a2dd6-7cc.js` | `wf_2b6a2dd6-7cc` | 7, 8 | first replication sets (Amendment 1) |
| `rf-influence-report-part-b-wf_1ec7b700-bd7.js` | `wf_1ec7b700-bd7` | 8, 9 | sealed-data report and its fact-check |
| `rf-influence-replication-extension-wf_d6236953-a5c.js` | `wf_d6236953-a5c` | 9, 10 | extended replication (Amendment 3) |
| `rf-influence-final-check-wf_7b1b93a1-fd5.js` | `wf_7b1b93a1-fd5` | 10 | fact-check of `REPORT.md`; completeness review |
| `rf-influence-closeout-repairs-wf_75f6fc42-67f.js` | `wf_75f6fc42-67f` | 11 | repairs after the completeness review |
| `rf-influence-round3-design-wf_42350acf-17d.js` | `wf_42350acf-17d` | 12, 13 | round 3: design (label repair, candidates, test sets) |
| `rf-influence-round3-refine-wf_c0fd61e7-340.js` | `wf_c0fd61e7-340` | 13, 14 | round 3: refinement of the candidates and its judge |
| `rf-influence-round3-protocol-wf_9a0804a2-32d.js` | `wf_9a0804a2-32d` | 14, 15 | round 3: test pipeline, Lagrange family, statistics (first start, 25 December) |
| `rf-influence-round3-generalise-wf_3c7d8b18-c08.js` | `wf_3c7d8b18-c08` | 15, 16 | round 3: Lagrange diagnosis, its adversarial check, the blind family |
| `rf-influence-round3-capselect-wf_549fd531-28c.js` | `wf_549fd531-28c` | 16, 17 | round 3: seventh development set, the normal-form cap, the judge |
| `round3-status-page-check-wf_b1618fdb-8a3.js` | `wf_b1618fdb-8a3` | 17 (additions) | fact-check of the interim status page |
| `rf-influence-round3-protocol-wf_9a0804a2-32d_resumed_26dec.js` | `wf_9a0804a2-32d` | 17, 18 | the same run resumed with an edited script: extension to sets L, H, U, the protocol, three adversarial reviews, the repair |
| `rf-influence-round3-prefreeze-check-wf_f46d7596-606.js` | `wf_f46d7596-606` | 18 | last check before the freeze: test-run path, the repairs, a cold read; fixes; confirmation |
| `rf-influence-round3-recompute-wf_89c19024-b6b.js` | `wf_89c19024-b6b` | 21, 22 | round 3: independent recomputation of the test (step 5) and its adversarial check |
| `rf-influence-round3-report-wf_a9c06757-bfc.js` | `wf_a9c06757-bfc` | 23 | round 3: report, exploratory notes, records, checks, owner page |

The logbook-entry column was filled from memory of the session and should be read as a guide;
the run ids are exact. Tasks that the coordinator gave to single agents outside these runs, and
the coordinator's own commands, are not in this folder. The agents' answers are not kept here
either; what they wrote into the campaign folder is.

Added 27 December 2026 (round 4):

| Script | Run id | Logbook entries | What it did |
|---|---|---|---|
| `rf-influence-round4-design-wf_118c97b6-0a1.js` | `wf_118c97b6-0a1` | 25 | round 4: three scouts (families, rule, horizon), two designs, two judges |
| `rf-influence-round4-build1-wf_294c6a31-055.js` | `wf_294c6a31-055` | 26 | round 4: merged design, generators and lists, rule library and text, first pre-pilot lock (not accepted) |
| `rf-influence-round4-build1b-wf_a6c9ea45-468.js` | `wf_a6c9ea45-468` | 26, 27 | round 4: closure rework of the lists, library repair, pilot code, statistician's reading, rebuilt pre-pilot lock and its adversarial check |
| `rf-influence-round4-second-code-wf_7885dd31-cda.js` | `wf_7885dd31-cda` | 26, 27 | round 4: independent second code from the rule text alone, comparison with the library, tolerances |
| `rf-influence-round4-build1c-wf_e7e7c5bf-c56.js` | `wf_e7e7c5bf-c56` | 27, 28 | round 4: rule amendment 1, the final pre-pilot lock and its check, second code brought to the amended text and compared again |
| `rf-influence-round4-pipeline-wf_9f7a8d47-a8a.js` | `wf_9f7a8d47-a8a` | 27 onward | round 4: test pipeline (stages, analysis), rehearsal on development stand-ins, simulations S1 to S8, three adversarial reviews, repair |
| `rf-influence-round4-status-page-wf_22de6b13-64d.js` | `wf_22de6b13-64d` | 28 | round 4: interim status for the owner, put first on the owner page, two checks, repair |
| `rf-influence-round4-build1d-wf_30775d4b-09e.js` | `wf_30775d4b-09e` | 28, 29 | round 4: narrow rebuild of the pre-pilot lock with the decisions of entry 28, and a check of what changed |
| `rf-influence-round4-status-page-2-wf_6fbc03fe-290.js` | `wf_6fbc03fe-290` | 31 onward | round 4: status for the owner after the pilots (lock registered, horseshoe gate not met, pilots of N2 and N3 ended), put first on the owner page, two checks, repair |
| `rf-influence-round4-freeze-prep-1-wf_6ac95d99-46b.js` | `wf_6ac95d99-46b` | 32 onward | round 4, before the freeze, part 1: brief of open decisions, independent check of the pipeline repair, audit of everything seen of each test family, differences between the registered lock and the pipeline |
| `rf-influence-round4-freeze-prep-2-wf_a931615a-650.js` | `wf_a931615a-650` | 33 onward | round 4, before the freeze, part 2: the two fixed readings, the sentence change of entry 33, the filled config, the protocol and the freeze notes, four adversarial reviews, repair |
| `rf-influence-round4-freeze-prep-3-wf_a6bedc35-d58.js` | `wf_a6bedc35-d58` | 34, 35 | round 4, before the freeze, part 3: the decisions of entry 34 written into protocol and notes; an independent read |
| `rf-influence-round4-freeze-prep-4-wf_6ac940fd-8e5.js` | `wf_6ac940fd-8e5` | 35, 36 | round 4, before the freeze, part 4: the decisions of entry 35 written into the documents; the test run on the final files |
| `rf-influence-round4-prefreeze-check-wf_acfabf5b-227.js` | `wf_acfabf5b-227` | 36 | round 4: the pre-freeze check (a) to (g) on the manifest as written, and an independent read of the last edits |
| `rf-influence-round4-recompute-build-wf_0e807283-5f5.js` | `wf_0e807283-5f5` | 39 onward | round 4: the independent recomputation built from the protocol text and tried on development records while the long runs are under way |
| `rf-influence-round4-recompute-raw-pass-wf_85807ce2-fbb.js` | `wf_85807ce2-fbb` | 40 | round 4: the raw-record pass of the independent recomputation (labels, shares, completeness, chain), built on development records before step 3 |
| `rf-influence-round4-report-wf_d83b39b9-423.js` | `wf_d83b39b9-423` | 42 onward | round 4: the report of the test, the front summary, replication section, registry rows and the result for the owner page; three checks; repair |
| `rf-influence-round4-recompute-parts-c-d-wf_1b6d0522-995.js` | `wf_1b6d0522-995` | 43 onward | round 4: parts (c) and (d) of the registered recomputation (sealed prediction files against each other; second code with its own directions; every bar again), built on development records, checked, run on the test |
| `rf-influence-round4-closeout-texts-wf_7852363d-22d.js` | `wf_7852363d-22d` | 45 | round 4 close-out: the texts brought up to date with entries 43 and 44, the one-page summary of the campaign, two checks, repair |
