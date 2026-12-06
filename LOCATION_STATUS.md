# Location status mapping

Discord status mapping is driven by the reviewed `g_scene_id` RAM global at
`0x03004334`. The host ignores transient values and requires a scene to remain
stable for roughly two seconds before publishing it.

Confirmed from the first manual runtime test:

| Scene ID | Discord status | Location |
| ---: | --- | --- |
| 6 | `At the farm` | Hayseed Farm, including the Barn |

The following names still need a live scene-ID observation or stronger static
evidence before being hard-coded:

- Burning Spoke
- Imperial Estates
- Fish-n-Chips
- Boat Docks
- Restaurant
- Waterfront Villa
- Someshines Sand Beach
- Library
- Hospital
- Clock Tower
- Dr. Turing Memorial Park
- The Turing Labyrinth
- Haunted Shack
- Paradise Island (special multiplayer/trade location)
- Sewer

Until then, the runtime reports `At scene N`. This is intentional: a wrong
location label is worse than a temporary numeric diagnostic while the map and
special multiplayer scene paths are being identified.
