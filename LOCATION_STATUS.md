# Location status mapping

Discord status mapping is driven by the reviewed `g_scene_id` RAM global at
`0x03004334`. The host ignores transient values and requires a scene to remain
stable for roughly two seconds before publishing it.

The supplied scene table maps all currently known IDs:

| ID | Location |
| ---: | --- |
| 000 | Outside Nicki's Store |
| 001 | Outside Biker Bar |
| 002 | Docks South |
| 003 | Outside Lab |
| 004 | Outside Clock Tower |
| 005 | Outside Library |
| 006 | Farm |
| 007 | Docks North |
| 008 | Outside Haunted House |
| 009 | Imperial Estates Yard |
| 010 | Memorial Park |
| 011 | Labyrinth |
| 012 | Outside Diner |
| 013 | Paradise Island |
| 014 | Outside Waterfront Villa |
| 015 | Animal Shelter |
| 016 | Barn Main Area |
| 017 | Barn Behind Truck |
| 018 | Barn Basement |
| 019 | Restrooms |
| 020 | Biker Bar |
| 021 | Paradise Island Home |
| 022 | Lab |
| 023 | Clock Tower Floor 1 |
| 024 | Clock Tower Floor 2 |
| 025 | Clock Tower Floor 3 |
| 026 | Country Cafe |
| 027 | Howe's Retail |
| 028 | Farm House |
| 029 | Farm Yard |
| 030 | General Store |
| 031 | Fitness Center Ring Room |
| 032 | Fitness Center Pool Room |
| 033 | Haunted House Floor 1 |
| 034 | Haunted House Basement |
| 035 | Haunted House Floor 2 |
| 036 | Hospital |
| 037 | Jail |
| 038 | Library |
| 039 | Imperial Estates Floor 1 |
| 040 | Imperial Estates Floor 2 |
| 041 | Club Rubb |
| 042 | Diner |
| 043 | Sewers |
| 044 | Nicki's Store |
| 045 | Paradise Island Store |
| 046 | Waterfront Villa Floor 1 |
| 047 | Waterfront Villa Basement |
| 048 | Waterfront Villa Floor 2 |
| 049 | Waterfront Villa Yard |

Values outside 0..49 are treated as transient boot/transition values and are
not published. Scene detection still waits for a stable value before sending
an update to Discord.
