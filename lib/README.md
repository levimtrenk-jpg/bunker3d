# Object library (shared by line A = bunker3d and line B = film2)
Levi 11.12.2026: every object built for a video is saved here as a starting point. Reuse it, but ALWAYS upgrade it (more detail, better materials) for the next video. Never ship it as-is a second time.

| Object | Where the code lives | Notes / what to upgrade next time |
|---|---|---|
| Corn kernel (popcorn + dent), whole, torn or cut in half with a section face | popcorn/pfilm.py: kshape, kmask, kernel, section_cap, hull_mat, section_mat | cut face still reads flat; add real endosperm texture from photos |
| Popped popcorn flake (foam wings + hull cup) | popcorn/pfilm.py: flake, shard, foam_mat | wings still lumpy; study photos of mushroom vs butterfly flakes |
| Mini camping burner with blue flames, gas canister, hose | popcorn/pfilm.py: burner, flame_mat | flames small in frame |
| Stainless pan with heat tint + wooden handle | popcorn/pfilm.py: pan, steel_ring_mat | |
| Round dial gauge (any unit, needle at any value) | popcorn/pfilm.py: dial | used as pressure gauge (bar) and thermometer (°C) |
| Steel ruler with real cm/mm ticks | popcorn/pfilm.py: ruler | |
| Tiny high-speed camera on tripod with LCD | popcorn/pfilm.py: hs_camera | |
| Museum glass case + brass plaque + ancient cob | popcorn/pfilm.py: cob_case | cob looks like beads, needs real kernel shapes |
| 2D steam layer (no volumes, painted after render) | popcorn/pfilm.py: STEAM2D, puff, wisp, paint_steam | fast and soft; tune alpha per scene |
| Signature giant table + pine backdrop | common/stage.py | |
| Eye macro (lids, lashes, iris, puncta), crust/rheum clump, drying tear on skin, half-cut eye + tear-film layers with falling dust, glowing tear ducts (x-ray), crying face, finger pulling a lid, spinning wall clock, alarm clock, woman actions (yawn, rub eye, sticky eye opening, sleep breathing) | bunker3d crust/: eyemacro.py, anim.py, halfeye.py, tearsect.py, humanscene.py | full list + scores in lib3d/INDEX.md; previews in project-files eye-crust/תצוגת ספרייה |
