# Underground Pumped Hydro Storage Cutaway

**Prince Kumar | Sandip University, Nashik | v1.0 | 27 December 2026**

> **Scope:** Original software-only Blender engineering concept. Not actual plant footage, certified engineering design, hardware commissioning or physical operation. No real PLC is present.

## Executive summary
Explain how pumped storage moves water between elevation levels to store electricity and can regenerate electricity when demand increases.

An educational cross-section uses two reservoir basins at different elevations, a visible penstock route, an opened underground powerhouse with two conceptual reversible units, draft tube outlets, a transformer yard and a grid-connection annotation.

![Genuine Blender overview](pumped_hydro_overview.png)

## Restore checklist
- Blender 4.3.2 native version was used for creation and independent re-open. No external textures or linked .blend libraries.
- Open `pumped_hydro.blend` directly using File > Open. Numpad 0 selects camera; middle mouse drag orbits. Use Shift+middle mouse to pan and scroll to zoom.
- Frame 1 is the overview; frame 97 selects the technical-detail camera. Scrub frames 17, 49, 145 and 192 to inspect animation.
- Render a still with F12. The verified cloud renderer uses Cycles CPU, 64 samples and no denoising (not supported by this build). Local machine performance has not been measured.
- To recreate from the original editable source, use this command in a folder with `industrial_scenes.py` (adjust the Blender executable path where necessary):

```bash
blender -b --python industrial_scenes.py -- --out rebuilt --scene pumped_hydro --render --samples 64 --width 1440 --threads 3
```

## Concept architecture
![Original concept architecture](architecture.png)

```mermaid
flowchart LR
  A["Upper storage reservoir"]
  B["Bidirectional penstock"]
  C["Reversible pump-turbine"]
  D["Lower storage reservoir"]
  A --> B --> C --> D
```

|Component|Concept representation|Qty|
|---|---|---:|
|Upper reservoir|Land surface water basin with concept embankment and intake rack|1|
|Penstock route|Visible cutaway conduit, branch routing and flange symbols|1 main + 2 branches|
|Powerhouse cavern|Exposed architectural support arch and equipment deck|1|
|Pump-turbine / motor-generator|Concept vertical shaft, casing and service platform|2 units|
|Lower reservoir|Water storage basin with schematic draft outlet|1|
|Electrical yard|Two visual GSU transformers and guardrails|1 yard|

## Scene tags (no physical PLC I/O)
|Native object/group|Data path|Type|Purpose|
|---|---|---|---|
|Illustrative flow direction marker|location|XYZ / metres|Symbolic bidirectional marker, not simulated water|
|Reservoir elevations|mesh|geometry only|Cutaway relationship only|

## Concept operating sequence
- Generation illustration: water moves from upper reservoir toward reversible turbine and lower reservoir.
- Electrical conversion is represented by the shaft and generator enclosure, with transformer yard downstream.
- Pumping illustration: external electricity drives the unit to move water back uphill.
- The scene represents the arrangement rather than a calculated hydraulic transient.

## Genuine validation evidence
- Blender 4.3.2, 355 native objects, 340 native meshes, 7,152 mesh vertices.
- 1 native animated object nodes; 2 camera bookmarks; 12/12 actual software checks.
- Check coverage is independent reopen, external reference scan, finite transforms, nonempty meshes, assigned materials, representative named assets, sampled keyframes, and camera marker switching. It does not establish safe real-world operation.

|Check|Status|
|---|---|
|Native independent reopen|PASS|
|No external linked .blend libraries|PASS|
|No unpacked external image references|PASS|
|Finite transforms / native mesh coordinates|PASS|
|Nonempty native meshes|PASS|
|All native meshes assigned material|PASS|
|Asset count: Upper reservoir water|PASS|
|Asset count: Lower water basin|PASS|
|Asset count: Motor-generator enclosure|PASS|
|Asset count: Illustrative flow direction marker|PASS|
|Animated native object transform changed at sampled frames|PASS|
|Frame camera bookmarks correctly switch|PASS|

![Genuine detail render](pumped_hydro_detail.png)

## Safety, known gaps and future validation
- No geological survey, civil design, head-loss or flow analysis, dam stability, pressure rating, cavitation or electricity storage rating.
- The cutaway height is compressed and does not set the head of any real plant.
- No simulation of actual water motion, converter, plant protection or electrical grid connection.

There is no IEC address table, PLC runtime, industrial network, safety E-stop, alarms or HMI; these are not applicable to the standalone Blender project.

## Primary engineering references
- [US Department of Energy: Pumped Storage Hydropower](https://www.energy.gov/cmei/water/pumped-storage-hydropower)
- [US Department of Energy: How Pumped Storage Hydropower Works](https://www.energy.gov/cmei/water/how-pumped-storage-hydropower-works)

## Files
- Native `.blend` editable source and original Blender-only generator.
- Original camera stills and original functional architecture diagram.
- Portable native verifier: `blender -b --python verify_and_render.py -- --folder . --scene pumped_hydro`; this creates fresh renders and updates local validation metadata, so use a working copy.
- Native validation JSON, verification/checksum manifest, report DOCX and PDF when included.

## Editable technical portfolio presentation

- [Download the 7-slide engineering presentation](pumped_hydro_Technical_Portfolio.pptx) — genuine native Blender render evidence, editable structure, software verification and scope limitations.


## Corporate documentation and native walkthrough

- [Corporate technical report (PDF)](Documentation/pumped_hydro_Corporate_Technical_Report.pdf) — 7 pages, actual native renders, architecture, modeling choices, materials, render settings, validation and restore.
- [Corporate project presentation (PPTX)](Documentation/pumped_hydro_Corporate_Project_Presentation.pptx) — 9 editable slides with standard native click-to-advance Fade transitions.
- [120-second native Blender walkthrough](https://github.com/iamprince3/Industrial-Engineering-Blender-Concepts/releases/download/native-walkthroughs-2026-12-27/PUMPED_HYDRO_Native_Blender_Walkthrough_120s.mp4) — 1440 × 892 video, original synthesized industrial ambience, verified native model capture.
- [Release and verification assets](https://github.com/iamprince3/Industrial-Engineering-Blender-Concepts/releases/tag/native-walkthroughs-2026-12-27)

![Actual native Blender viewport, walkthrough time 58 seconds](pumped_hydro_actual_walkthrough_capture.png)

The video is an edited recording of this original Blender concept, not a physical industrial installation or actual factory footage.
