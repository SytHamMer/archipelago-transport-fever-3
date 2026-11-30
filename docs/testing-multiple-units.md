# In-game test plan: multiple units follow the vehicle tiers (issue #2)

Status: passed in game (all steps, including taking an item back). Kept to retest after changes to the catalog or the locks. Nothing here needs a real multiworld: `scripts/dev_inbox.py` writes
the items the client would send, the mod applies them within about 2 seconds.

## Expected result

A multiple unit is unlocked like the other trains, by the first year of its latest car (eras 1920 and 1960):

| Progressive Rail Vehicles received | Multiple units for sale |
|---|---|
| 0 (Rail Transport only) | none |
| 1 | EMD F (1949), and DB VT 11.5 (1957) with the Deluxe DLC |
| 2 | all of them (the other 12 are from 1964 to 2025) |

Without **Rail Transport** the Multiple Units tab must be empty too (the depot itself is locked).

## Steps

1. Install the mod from the branch (game closed):
   ```powershell
   venv\Scripts\python scripts\install_mod.py --update
   ```
2. Start the game on a new map, in any start year (the tiers do not depend on it). Let it load to the map.
3. Write the first state, with the game running (the client must not be running):
   ```powershell
   venv\Scripts\python scripts\dev_inbox.py --seed units-1 "Rail Transport"
   ```
   Build a rail depot, open the vehicle store and its **Multiple Units** tab. **Expected: empty.**
4. Add one tier:
   ```powershell
   venv\Scripts\python scripts\dev_inbox.py --seed units-1 "Rail Transport" "Progressive Rail Vehicles"
   ```
   Wait 2 to 4 seconds, reopen the store. **Expected: only EMD F (and DB VT 11.5 with the DLC).**
5. Add the second tier:
   ```powershell
   venv\Scripts\python scripts\dev_inbox.py --seed units-1 "Rail Transport" "Progressive Rail Vehicles" "Progressive Rail Vehicles"
   ```
   **Expected: the 13 (or 14) units, Fuxing Hao included.**
6. Take back an item (write step 4's state again). **Expected: the units of the second tier disappear again.**
7. Check the log after quitting the game:
   ```powershell
   venv\Scripts\python scripts\check_units_log.py
   ```
   **Expected:** `OK ... 13 multiple units in the catalog` (14 with the DLC). A `multiple units failed:` line means the
   units could not be read in the mod's context: send me that line.

## Also look at

- The other trains still follow their tiers as before (a steam locomotive before 1920 for 0 items, and so on).
- The other modes are not affected: road, tram, water and air vehicles keep their tiers.
- A line that already uses a unit keeps running when the item is taken back (locks only hide the store).
- If a unit is bought through another way than the store (the vehicle menu of a depot, "replace vehicle" dialog), note
  whether it can still be chosen: that would be a second place where the game lists units.
- The multiple units of another mod, if you have one installed, follow the same tiers.

## If it does not work

Note which of the steps above fails, and send the `ARCHIPELAGO` lines of `stdout.txt`
(`...\3493540\local\crash_dump\stdout.txt`). The most likely causes are in the mod's reading of the units, logged by
`multiple units failed:`, or a second list of units in the game's interface that is not the vehicle store.
