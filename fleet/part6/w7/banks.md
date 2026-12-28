# Door clearance and wall panels

The [previous scan](thresholds-29.json) left three fitted doors with a jamb more than 16 cm below grade. [The current scan](thresholds-32.json) found zero among 1,564 fitted entrances across 400 chunks. Door positioning now considers the whole frame width, so the raw count before vertical adjustment changed from 295 to 293. The steepest approaches can rise up to 60 cm above centre grade. All 72 centres higher than 15 cm have steps. 146 entrances use 228 treads. The maximum drop from final nosing centre to terrain was 16.96 cm. Slopes still intersect tread ends. This measures the mesh height at sample points and does not certify navigability or every building in the city.

## What the images changed

The north house exposed a placement bug the grade test could never catch. The centre of the door lay in the joint between two wall sections, so both slabs covered the portal. The fitter now seats the jambs clear of both faces. The ridge had an untagged projecting window blocking the glass door. Window relocation requires a nearby obstructed entrance, an upper wall on the same source and enough width and height. The frame shows a cleared entrance. The new mount is above the crop and has only a geometry test.

Two garden wall styles used as structural facades had triangular projections and stretched brick. 2,146 qualifying panels below verified intermediate floors now use the masonry batch with a solid plaster finish, painted trim and a scalloped head. An initial second box per panel pushed the north view to 294,731 triangles (+5.05%). The final shader draws the shallow band on the same panel, dropping that view to 286,367 (+2.07%). Other aspects of the view changed, including the exposed carved portal. The narrow south approach and the steep downhill face below the ridge stairs still need review.

## Reproduction

Use the production build, the capture browser setup and separate location anchors for these widely separated sites. An exploratory sweep with one shared anchor showed the wrong detail level at the ridge. It is excluded from comparisons. Each row below uses the same camera, high preset, daytime, RD 800, pixel ratio 1, two warmup and two measurement ticks. Native 1280×800, zero page errors. Use the previous build at 9de8368a with the current harness for the three new baselines. The existing east control is from iteration 29. The intermediate geometry trial is retained as a failure in the ledger.

```sh
node --experimental-strip-types tools/qa/v023/bay-audit.mjs --thresholds
export W7=1 BANKS=1 CORRIDORS=1 SILLS=1 BENCH=1 TICKS=2 WAIT=420 SLOT=day
MODE=iter32 LOC='^(bank.*|slope)$' SHOT='^(east|north|south|ridge)$' OUT=/tmp/banks32 node tools/qa/v023/capture.mjs
python3 tools/qa/v023/w7.py
```

Paths relative to research/qa/part6-w7 use the prefix warm_ before the phase and the suffix __high__day.png after the stem.

|Stem|Earlier phase|Final phase|Draws|Triangles|Software ms/frame|
|---|---|---|---:|---:|---:|
|banks__south|pre30|iter32|56 → 55|258217 → 248785|516 → 896|
|bank_north__north|pre31|iter32|58 → 58|280555 → 286367|497 → 743|
|bank_ridge__ridge|pre31|iter32|66 → 65|143027 → 138947|690 → 676|
|slope__east|iter29|iter32|53 → 53|161173 → 159697|557 → 620|

Geometry is within the 5% limit in these four pairs. Short software samples got slower in three views, significantly so at the south and north houses. No FPS improvement established. No new hardware or potato measurements, citywide calibration or street life recapture. Production build and tsc --noEmit passed on the source mirror. v021 passed 15/15 and v023 passed 74/74. Historical ledger means including failures are day 4.003 (368), golden 3.931 (318) and night 3.932 (292).
