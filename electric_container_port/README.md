# Electrified Container Terminal

**Prince Kumar | Sandip University, Nashik | v1.0 | 27 December 2026**

> **Scope:** Original software-only Blender engineering concept. Not actual plant footage, certified engineering design, hardware commissioning or physical operation. No real PLC is present.

## Executive summary
Explain the physical interactions of ship unloading, electric cargo transport, container storage and shore power in modern freight automation.

A compressed intermodal terminal concept features a container vessel, two braced ship-to-shore gantries with animated trolley assemblies, four yard storage rows, three battery-AGV models, lane segregation, charging cabinets and an illustrative shore-power route.

![Genuine Blender overview](electric_container_port_overview.png)

## Restore checklist
- Blender 4.3.2 native version was used for creation and independent re-open. No external textures or linked .blend libraries.
- Open `electric_container_port.blend` directly using File > Open. Numpad 0 selects camera; middle mouse drag orbits. Use Shift+middle mouse to pan and scroll to zoom.
- Frame 1 is the overview; frame 97 selects the technical-detail camera. Scrub frames 17, 49, 145 and 192 to inspect animation.
- Render a still with F12. The verified cloud renderer uses Cycles CPU, 64 samples and no denoising (not supported by this build). Local machine performance has not been measured.
- To recreate from the original editable source, use this command in a folder with `industrial_scenes.py` (adjust the Blender executable path where necessary):

```bash
blender -b --python industrial_scenes.py -- --out rebuilt --scene electric_container_port --render --samples 64 --width 1440 --threads 3
```

## Concept architecture
![Original concept architecture](architecture.png)

```mermaid
flowchart LR
  A["Container vessel"]
  B["STS gantry / spreader"]
  C["Electric AGV route"]
  D["Yard / charging zone"]
  A --> B --> C --> D
```

|Component|Concept representation|Qty|
|---|---|---:|
|Container ship|Original vessel hull, bridge structure and deck cargo|1|
|Ship-to-shore crane|Braced gantry with boom, trolley, spreader and rope geometry|2|
|Container models|Representative 20-foot exterior dimensions with corrugation geometry|Deck and yard stacks|
|Battery AGV|Low deck, wheels, mast; straight keyframed travel|3|
|Charging cabinets|Visual DC charging island/barrier|3|
|Shore-power cabinets|Schematic cable connection to docked vessel|2|
|Traffic markings|Designated lanes, illustrative segregation|3 lanes|

## Scene tags (no physical PLC I/O)
|Native object/group|Data path|Type|Purpose|
|---|---|---|---|
|STS traversing trolley|location|XYZ / metres|Two prescribed trolley translations|
|Battery AGV|location|XYZ / metres|Three prescribed vehicle translations|

## Concept operating sequence
- A ship-to-shore crane is illustrated over the vessel and quay.
- The animated trolley moves horizontally with a spreader at a fixed demonstration height; no live lifting occurs.
- AGV models translate in separate visual lanes toward the storage side.
- Concept charging island and shore-based power connection illustrate electrification support.

## Genuine validation evidence
- Blender 4.3.2, 3,481 native objects, 3,461 native meshes, 36,716 mesh vertices.
- 5 native animated object nodes; 2 camera bookmarks; 12/12 actual software checks.
- Check coverage is independent reopen, external reference scan, finite transforms, nonempty meshes, assigned materials, representative named assets, sampled keyframes, and camera marker switching. It does not establish safe real-world operation.

|Check|Status|
|---|---|
|Native independent reopen|PASS|
|No external linked .blend libraries|PASS|
|No unpacked external image references|PASS|
|Finite transforms / native mesh coordinates|PASS|
|Nonempty native meshes|PASS|
|All native meshes assigned material|PASS|
|Asset count: STS traversing trolley|PASS|
|Asset count: Battery AGV |PASS|
|Asset count: AGV DC charger shell|PASS|
|Asset count: Shore power connecting station shell|PASS|
|Animated native object transform changed at sampled frames|PASS|
|Frame camera bookmarks correctly switch|PASS|

![Genuine detail render](electric_container_port_detail.png)

## Safety, known gaps and future validation
- No actual crane capacity, ISO conformity, dynamic container load, collision-avoidance or safe operational program.
- Container dimensions use nominal 20-foot geometry only; layout proportions are compressed to create an educational display.
- AGV animation is simple prescribed translation; it is not a fleet scheduler, machine controller or verified operational trajectory.

There is no IEC address table, PLC runtime, industrial network, safety E-stop, alarms or HMI; these are not applicable to the standalone Blender project.

## Primary engineering references
- [Port of Rotterdam: Making Maasvlakte 2 more sustainable](https://www.portofrotterdam.com/en/building-port/sustainable-port/making-maasvlakte-2-more-sustainable)
- [Port of Rotterdam: Rotterdam World Gateway shore power](https://www.portofrotterdam.com/en/news-and-press-releases/rotterdam-world-gateway-container-terminal-invests-in-shore-based-power)

## Files
- Native `.blend` editable source and original Blender-only generator.
- Original camera stills and original functional architecture diagram.
- Portable native verifier: `blender -b --python verify_and_render.py -- --folder . --scene electric_container_port`; this creates fresh renders and updates local validation metadata, so use a working copy.
- Native validation JSON, verification/checksum manifest, report DOCX and PDF when included.

## Editable technical portfolio presentation

- [Download the 7-slide engineering presentation](electric_container_port_Technical_Portfolio.pptx) — genuine native Blender render evidence, editable structure, software verification and scope limitations.


## Corporate documentation and native walkthrough

- [Corporate technical report (PDF)](Documentation/electric_container_port_Corporate_Technical_Report.pdf) — 7 pages, actual native renders, architecture, modeling choices, materials, render settings, validation and restore.
- [Corporate project presentation (PPTX)](Documentation/electric_container_port_Corporate_Project_Presentation.pptx) — 9 editable slides with standard native click-to-advance Fade transitions.
- [120-second native Blender walkthrough](https://github.com/iamprince3/Industrial-Engineering-Blender-Concepts/releases/download/native-walkthroughs-2026-12-27/ELECTRIC_CONTAINER_PORT_Native_Blender_Walkthrough_120s.mp4) — 1440 × 892 video, original synthesized industrial ambience, verified native model capture.
- [Release and verification assets](https://github.com/iamprince3/Industrial-Engineering-Blender-Concepts/releases/tag/native-walkthroughs-2026-12-27)

![Actual native Blender viewport, walkthrough time 58 seconds](electric_container_port_actual_walkthrough_capture.png)

The video is an edited recording of this original Blender concept, not a physical industrial installation or actual factory footage.
