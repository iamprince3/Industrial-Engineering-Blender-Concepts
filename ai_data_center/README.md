# Liquid-Cooled AI Compute Hall

**Prince Kumar | Sandip University, Nashik | v1.0 | 27 December 2026**

> **Scope:** Original software-only Blender engineering concept. Not actual plant footage, certified engineering design, hardware commissioning or physical operation. No real PLC is present.

## Executive summary
Communicate how a direct-to-chip liquid cooling facility uses a technology cooling circuit isolated from a facility water circuit through a coolant distribution unit, with representative redundant pumping.

A native 3D data-center hall with sixteen representative rack assets, rear liquid manifolds, overhead supply/return pipes, separate CDU skids, plate heat exchangers, paired circulation pumps, dry cooler heat rejection units, power distribution and service aisles.

![Genuine Blender overview](ai_data_center_overview.png)

## Restore checklist
- Blender 4.3.2 native version was used for creation and independent re-open. No external textures or linked .blend libraries.
- Open `ai_data_center.blend` directly using File > Open. Numpad 0 selects camera; middle mouse drag orbits. Use Shift+middle mouse to pan and scroll to zoom.
- Frame 1 is the overview; frame 97 selects the technical-detail camera. Scrub frames 17, 49, 145 and 192 to inspect animation.
- Render a still with F12. The verified cloud renderer uses Cycles CPU, 64 samples and no denoising (not supported by this build). Local machine performance has not been measured.
- To recreate from the original editable source, use this command in a folder with `industrial_scenes.py` (adjust the Blender executable path where necessary):

```bash
blender -b --python industrial_scenes.py -- --out rebuilt --scene ai_data_center --render --samples 64 --width 1440 --threads 3
```

## Concept architecture
![Original concept architecture](architecture.png)

```mermaid
flowchart LR
  A["Server cold plates / rack manifolds"]
  B["Technology cooling loop"]
  C["CDU heat exchanger"]
  D["Facility heat rejection"]
  A --> B --> C --> D
```

|Component|Concept representation|Qty|
|---|---|---:|
|Compute cabinets|Representative rack fronts, server trays, LEDs and rear manifolds|16 racks|
|CDU skids|Generic plate heat exchanger, two circulation pumps, common colored suction/discharge headers, conceptual isolation valve handles, control cabinet|2 skids|
|Technology coolant piping|Blue supply / red return concept routes|2 headers per row|
|Facility loop|Teal / orange concept supply-return, separate from technology liquid|2 colors|
|Heat rejection units|Dry cooler coil, annular shroud and rotating fan geometry|2 units|
|Power distribution cabinets|Visual switchgear only, no energization|3|
|Operator station and aisle marks|Illustrative console and safety wayfinding|1 station|

## Scene tags (no physical PLC I/O)
|Native object/group|Data path|Type|Purpose|
|---|---|---|---|
|Axial fan rotor|rotation_euler.z|rad|Eight rotating cooling-fan graphics|
|TCS / facility loop|mesh|geometry only|Separate schematic fluid circuits|

## Concept operating sequence
- Illustrate heat absorption by server cold plates (the plates themselves are not exposed in every tray).
- Collect heated coolant on the rack return header and convey toward the CDU.
- Transfer heat across the separate plate heat exchanger without mixing the two conceptual fluid circuits.
- Show the facility heat rejection units and separate delivery/return path, with two skids as illustrative redundancy.

## Genuine validation evidence
- Blender 4.3.2, 2,118 native objects, 2,080 native meshes, 37,656 mesh vertices.
- 8 native animated object nodes; 2 camera bookmarks; 13/13 actual software checks.
- Check coverage is independent reopen, external reference scan, finite transforms, nonempty meshes, assigned materials, representative named assets, sampled keyframes, and camera marker switching. It does not establish safe real-world operation.

|Check|Status|
|---|---|
|Native independent reopen|PASS|
|No external linked .blend libraries|PASS|
|No unpacked external image references|PASS|
|Finite transforms / native mesh coordinates|PASS|
|Nonempty native meshes|PASS|
|All native meshes assigned material|PASS|
|Asset count:  server tray|PASS|
|Asset count: CDU skid base|PASS|
|Asset count: Axial fan rotor|PASS|
|Asset count: Plate exchanger end frame|PASS|
|Asset count: Technology cooling loop overhead|PASS|
|Animated native object transform changed at sampled frames|PASS|
|Frame camera bookmarks correctly switch|PASS|

![Genuine detail render](ai_data_center_detail.png)

## Safety, known gaps and future validation
- No hydraulic balancing, thermal capacity, fluid temperature, condensation, leak detection, pump curves, live PLC control or actual PUE are calculated.
- Cable and pipe traces illustrate routing relationships; no pressure rating, vendor specification or pipe fabrication is validated.
- A cold plate is represented functionally by the rack manifold; no GPU cooling product is reverse engineered.

There is no IEC address table, PLC runtime, industrial network, safety E-stop, alarms or HMI; these are not applicable to the standalone Blender project.

## Primary engineering references
- [Open Compute Project: liquid cooling cold plate requirements](https://www.opencompute.org/documents/ocp-acs-liquid-cooling-cold-plate-requirements-pdf)
- [OCP: Deschutes 5 in-row CDU](https://www.opencompute.org/marketplace/facilities-physical-infrastructure/ocp-deschutes-5-in-row-cdu/)

## Files
- Native `.blend` editable source and original Blender-only generator.
- Original camera stills and original functional architecture diagram.
- Portable native verifier: `blender -b --python verify_and_render.py -- --folder . --scene ai_data_center`; this creates fresh renders and updates local validation metadata, so use a working copy.
- Native validation JSON, verification/checksum manifest, report DOCX and PDF when included.

## Editable technical portfolio presentation

- [Download the 7-slide engineering presentation](ai_data_center_Technical_Portfolio.pptx) — genuine native Blender render evidence, editable structure, software verification and scope limitations.


## Corporate documentation and native walkthrough

- [Corporate technical report (PDF)](Documentation/ai_data_center_Corporate_Technical_Report.pdf) — 7 pages, actual native renders, architecture, modeling choices, materials, render settings, validation and restore.
- [Corporate project presentation (PPTX)](Documentation/ai_data_center_Corporate_Project_Presentation.pptx) — 9 editable slides with standard native click-to-advance Fade transitions.
- [120-second native Blender walkthrough](https://github.com/iamprince3/Industrial-Engineering-Blender-Concepts/releases/download/native-walkthroughs-2026-12-27/AI_DATA_CENTER_Native_Blender_Walkthrough_120s.mp4) — 1440 × 892 video, original synthesized industrial ambience, verified native model capture.
- [Release and verification assets](https://github.com/iamprince3/Industrial-Engineering-Blender-Concepts/releases/tag/native-walkthroughs-2026-12-27)

![Actual native Blender viewport, walkthrough time 58 seconds](ai_data_center_actual_walkthrough_capture.png)

The video is an edited recording of this original Blender concept, not a physical industrial installation or actual factory footage.
