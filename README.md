# The Fourth Era Ledger v1.0.0

**Seven Original, Lore-Accurate Fourth Era Books for Skyrim SE / AE**

## Overview

*The Fourth Era Ledger* adds seven completely original, freshly written in-universe books spanning the length of Skyrim — from Winterhold's shattered harbor to Markarth's humming bronze pipes and the pilgrim steps above Ivarstead. Every word is newly authored (zero copied text from vanilla Skyrim or any other mod), formatted with Skyrim Scaleform pagination, and built as an **ESL-flagged (`0x00000200`) FormVersion 44** plugin (`FourthEraLedger.esp`) with **zero vanilla record overrides**.

## The Seven Volumes

| FormID | Title | Author & Date | Summary |
| --- | --- | --- | --- |
| `0x000800` | *The Tide-Bell of Winterhold* | Halvor Stone-Tally (4E 124) | A harbormaster's surviving tally of the storms of Sun's Dusk, 4E 122, when the Sea of Ghosts claimed Winterhold while the College stood alone. |
| `0x000801` | *On the Ink of the White-Gold Concordat* | Caelia Varo (4E 178) | A retired Imperial courier's reflections on the Great War (4E 171–175), Titus Mede II, the Battle of the Red Ring, and the Second Treaty of Stros M'Kai (4E 180). |
| `0x000802` | *Notes on the Skyforge and Its Silence* | Torsten Ash-Hand (4E 194) | A journeyman smith's notebook on Whiterun's ancient stone eagle, Jorrvaskr, and working steel beside the Gray-Mane hearth. |
| `0x000803` | *Listening to the Bronze: A Miner's Primer* | Maren Silver-Pick (4E 189) | A Reach surveyor's field guide to Markarth's Dwemer masonry, steam conduits, Cidhna Mine, and the stillness since 1E 700. |
| `0x000804` | *Letters from the Gray Quarter to Raven Rock* | Ralen Indoril-Kin & Velyn Sarethi (4E 196) | Epistolary letters linking Windhelm's Gray Quarter and House Redoran's Raven Rock after the Red Year (4E 5) and 4E 16 grant of Solstheim. |
| `0x000805` | *The Canal-Keeper's Almanac of Riften* | Bramwell Reed (4E 191) | A lock-warden's wry seasonal almanac of Lake Honrich, Black-Briar barges, Ratway sluices, and unspoken chalk marks by cellar grates. |
| `0x000806` | *A Counting of the Seven Thousand Steps* | Sister Aelwen (4E 199) | A pilgrim's quiet notebook climbing from Ivarstead past the weathered emblems of the Throat of the World to High Hrothgar. |

## Where to Find Them in Skyrim's Loot

Distribution runs additively at runtime via **SkyPatcher 8.0.1** (self-gated by `FourthEraLedger.esp.ini` so nothing runs unless the plugin is active — **zero conflicts** with *Open World Loot*, *Unread Books Glow Redone*, *DDS Workshop Books Retexture*, or any leveled-list patch!):

### Leveled Lists (`SkyPatcher/leveledList/FourthEraLedger/FourthEraLedger.esp.ini`)
- `LItemBookClutter` (`Skyrim.esm|000D9F89`): all 7 volumes (bookshelves, inns, homes, forts)
- `LItemBook1All` (`Skyrim.esm|0003FFFC`): common world books (Vols. 3, 5, 6, 7)
- `LItemBook2All` (`Skyrim.esm|0003FFFD`): dungeon & ruin lore books (Vols. 1, 2, 4, 7)
- `LItemBook3All` (`Skyrim.esm|0003FFFE`): valuable & boss chest books (Vols. 1, 2, 3, 4)
- `LootBookRandom05` (`Skyrim.esm|0010E0E4`): all 7 volumes (random loot chests)
- `LItemVigilantBooks` (`Skyrim.esm|0010BFF1`): Vigilant & lore-hunter loot (Vols. 2, 7)

### Merchant Chests (`SkyPatcher/container/FourthEraLedger/FourthEraLedger.esp.ini` — direct `BOOK` entries only)
- **Urag gro-Shub (Arcanaeum, College of Winterhold)** — carries all 7 volumes
- **Belethor's General Goods (Whiterun)** — Vols. 2, 3, 7
- **Farengar Secret-Fire (Dragonsreach, Whiterun)** — Vols. 1, 3, 4
- **The Riverwood Trader (Riverwood)** — Vols. 6, 7
- **Bits and Pieces (Solitude)** — Vols. 1, 2
- **The Pawned Prawn (Riften)** — Vols. 5, 6
- **Arnleif and Sons (Markarth)** — Vols. 2, 4

## Installation

1. Requires **SKSE64** and **SkyPatcher** (already present in `JOJ - Jaiyes` at v8.0.0/8.0.1 with leveled-list and container patching enabled).
2. Install `FourthEraLedger-1.0.0.zip` via **Mod Organizer 2** or **Vortex** and enable `FourthEraLedger.esp` (ESL-flagged — consumes zero full plugin slots).

## Compatibility with `JOJ - Jaiyes`

- Zero vanilla record overrides and `Skyrim.esm` as sole master.
- Uses vanilla `Clutter\Books\*.nif` models and verified `STAT` `INAM` records, so `DDS Workshop - Books and Paper Retexture` and `Unread Books Glow Redone` apply automatically.
- Direct `BOOK` forms only are added to merchant chests (never leveled lists inside containers).
- Read-only inspection only — `G:\modlists\JOJ` was never modified.

## How It Was Tested (Verified Offline)

- **Clean-room ESP binary build & round-trip parse (`tools/build_esp.py` + `tests/test_ledger.py`)**: confirmed `TES4` header, ESL flag `0x0200`, non-localized inline strings, FormVersion `44`, `Skyrim.esm` sole master, all 7 `BOOK` records in ESL range `0x800..0x806`, valid `OBND`/`DATA`/`KWDA` (`VendorItemBook`), balanced Scaleform HTML tags (`<p>`, `<b>`, `<i>`), `[pagebreak]` markers, and valid CP1252 text (>1,200 chars each).
- **Live cross-master verification against real `G:\modlists\JOJ\Stock Game\Data\Skyrim.esm`**: verified every single `INAM` (`STAT`), `KYWD`, `LVLI`, and `CONT` FormID exists in `Skyrim.esm` with the exact expected record signature.
- **SkyPatcher 8.0.1 validation**: confirmed UTF-8 without BOM, filename self-gating, exact `filterByLLs`/`addOnceToLLs` and `filterByContainers`/`addOnceToContainers` syntax, and every `FourthEraLedger.esp|...` FormID matches a real `BOOK` record.
- **MO2 ZIP package check**: inspected all archive entries in `FourthEraLedger-1.0.0.zip`.

## What Has NOT Been Tested

- Live in-game loading of `FourthEraLedger.esp` in Skyrim SE/AE alongside `JOJ - Jaiyes`.
- In-game Scaleform book page-break visual wrapping (checking no single page overflows the parchment margins).
- Live merchant inventory refresh and random chest loot drops via SkyPatcher (existing saves may need a 48-hour vendor reset to stock the new volumes).

## Credits & License

All prose, tooling, tests, and SkyPatcher configs are 100% original clean-room work licensed under **GPL-3.0-or-later**. See [LICENSE](LICENSE).

---

The Fourth Era Ledger adds seven original, lore-accurate books spanning Skyrim's holds, written in authentic voices from harbormasters to pilgrims.
Packaged as a zero-conflict ESL-flagged plugin with additive SkyPatcher loot and vendor distribution, it enriches bookshelves and merchant stocks without touching vanilla records.
