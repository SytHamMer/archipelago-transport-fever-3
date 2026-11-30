# Improvements to make

Points noted while testing, to be done later. Each one says what is wrong, why it matters, and how it could be done.
Newest at the end of each section. Nothing here is started unless it says so.

**Balance can only be tuned with feedback from real games** (see "Status and feedback" in the README): the values of this world are a first guess from the game's data and a few solo test games.

## Done: multiple units follow the vehicle tiers (issue #2)

Reported by TheBigMissel ([issue #2](https://github.com/SytHamMer/archipelago-transport-fever-3/issues/2)) on 0.1.1:
all the multiple units of the game (13, plus one with the Deluxe DLC) could be bought as soon as Rail Transport was
received. **Fixed and tested in game** (units hidden without Rail Transport, EMD F and DB VT 11.5 with one Progressive
Rail Vehicles, all of them with two, and hidden again when an item is taken back).

- **Cause:** a multiple unit (`.mu.lua`) is its own element of the vehicle store, hidden only if its own path is in
  `vehicleFilter.disabledVehicles`. The mod's catalog only listed the `.mdl` models, so no unit was ever locked, and the
  store's own date check no longer hid them because the mod frees the years of the cars (units have no `availability`
  of their own: the store dates them from their cars).
- **Fix:** the catalog also lists `api.res.multipleUnitRep`, each unit dated by the latest first year of its cars
  (`unit_entry` in `ap_locks.lua`), so the existing locks apply. Units of other mods are covered too. A failure reading
  the units is logged (`multiple units failed:`) and leaves them out instead of losing the whole catalog. The log has
  the line `catalog multiple units: N`.
- **How it was tested:** [testing-multiple-units.md](testing-multiple-units.md) and `scripts/check_units_log.py`.

## Checks that fit the map and the game

### 1. Only ask for cargos the map can produce (done on the `cargo-balance` branch)

- **Problem:** the delivery checks (`delivered:<cargo>:<tier>`) cover all 28 cargos of the temperate climate. Some
  biomes and maps have no industry for some of them, so the check can never be reached.
- **Why it matters:** an impossible check is a location that can hold a progression item nobody can reach. The
  multiworld then cannot be completed.
- **Constraint:** the multiworld is generated before the game exists, so the world cannot look at the map.
- **Ideas:**
  - a YAML option to choose the cargos (or the climate) that deliveries cover, checked against the game's cargo list;
  - a preset per climate/biome with the cargos that exist there (to be measured from the game's industries and
    climates);
  - at least a warning in the client when a check needs a cargo that the loaded map has no producer for.

### 2. Cargo difficulty (done on the `cargo-balance` branch)

- **Problem:** every cargo has the same delivery tiers (100, 500, 2,000, 10,000) and the same access rules. A car or
  a machine, which needs a whole production chain, is far harder to deliver than vegetables or grain.
- **Ideas:**
  - give each cargo a difficulty level (raw material, intermediate good, final good) from its position in the
    production chains;
  - scale the tiers by difficulty (smaller amounts for hard cargos);
  - make the logic reflect it: hard cargos need more items (modes, vehicle tiers, the matching cargo class) than easy ones;
  - let the YAML choose how many of each level are checks.

## Archipelago contracts can block the game's own subsidies

Reported by a tester: no regular subsidies show up in their game, so the "N missions completed" checks
(`mission_checks`, 3 by default) cannot be reached.

- **Problem:** the game stops offering its own subsidies while five contracts are active, and our contracts count as
  active once accepted (no deadline, so they stay active). A player who accepts every Archipelago contract ends up
  with no game subsidies, so mission checks can never be completed. The limit is in the engine (not visible in the
  scripts), so the cause is not confirmed in game yet.
- **Done (docs, on the `docs/subsidies-warning` branch):** README, installation guide and `setup_en.md` now say clearly
  **not to accept the Archipelago contracts** (a check is reached without it, as already documented), why (five
  accepted contracts stop the game's subsidies), what to look at when no subsidy shows up, and that
  `mission_checks: 0` removes the checks that depend on them. The default stays 3.
- **To do (in game):** add the same advice as a help text, in the game (text of the contract itself, a notification
  or the mod's description) or elsewhere: to be decided together.
- **To do (mod, to study):** keep at most four Archipelago contracts active so a place always stays free for the
  game's subsidies, or keep ours out of the count (risky: the contract window reads that list). First confirm in game
  that the limit is five and that our contracts count.

## Economy

- **Done on the `free-years` branch (to check in game):** instead of fighting the date-based prices, the start year is
  free (see below); money amounts are in 1900 money and follow the game's inflation (x6 in 2020), loans are left to the
  game by default (`loan_scale` 100).
- The era coefficient of depots and stations never showed in the displayed price, so the `ap_costs.lua` experiment
  (branch `cargo-balance`) was dropped.
- Vehicle prices are computed by the engine (`price = -1`) and follow the date.

## Start year

- **Experiment on the `free-years` branch:** the first years of vehicles, road and track types, stations and depots are
  set to 0 at load, with the real year kept in `notificationSortKey`, so any start year works and an early start gets
  the early prices (which follow the date). To check in game: that the tiers still follow the real years, that nothing
  that should be locked shows up, that the menus are not cluttered by the era variants of depots and stations, and that
  towns and industries behave in an early year.

## Vehicles unlocked one by one (idea, not started)

- **Today:** vehicles come in three tiers per mode (before 1920, 1920 to 1960, after 1960), unlocked by the
  "Progressive ... Vehicles" items.
- **Idea:** one item per vehicle, so each check can unlock a single bus, truck, train or ship. Planned as a later version
  attempt on its own branch; if it turns out too complex the world stays as it is (0.1.0).
- **Feasible:** the mod already locks vehicle by vehicle (the tier is only computed from the vehicle's year).
- **Hard parts:**
  - the generator needs a fixed list of vehicles (name, mode, year, cargos carried), which only exists in the game:
    the mod would have to dump it, and the world would store it like `cargo_data.py`;
  - dozens of vehicles per mode make hundreds of items: the pool and the number of checks have to be rebalanced, or
    only some vehicles become individual items;
  - the logic of the delivery checks must know which vehicles carry which cargo, or a delivery could become impossible;
  - vehicles from other mods, and the era variants of depots and stations (which follow the vehicle tiers today).
- **Plan:** a YAML option (tiers by default, single vehicles optional), road first (the mode verified in game), a dump
  of the catalog as the first step.

## DeathLink

- Receive only for now. A TF3 "death" to send (for example going bankrupt) is an open question.
- The loss amount is set by the YAML option `death_link_loss` (exact, not scaled).
- The effect is applied when the mod next reads the inbox; a death received while the game is closed is lost (the server does not replay deaths).

## Known minor issues (from earlier reviews)

- The locks flicker for up to 2 seconds when the client reconnects.
- A money effect that is in flight while the seed changes can, in a narrow window, be booked for the old seed.
- The "too few checks" message could say more clearly which options to raise.

## Not verified in game yet

- Tram, water and air menus in detail; first line and delivery checks for each mode; rail tier C at its real year
  bounds; air mode.
- A multiworld with a game other than Transport Fever 3 and Satisfactory, and with more than two players.

## Before proposing the world upstream

- The world docs, the `WebWorld` and the review against Archipelago's guidelines are done: what is left (mod hosting
  and download link, bug report page, maintainer duties, web host tests, manual check) is in
  [upstream-pr-readiness.md](upstream-pr-readiness.md).
- Nothing is pushed or proposed to the official repository until the user says so.
## In-game history and other interfaces (idea for 0.2.0, not started)

- **Idea:** a way to see, at any time, what was received and what is open, beyond the short-lived notifications:
  an in-game history of the received items (who sent what, for which check), possibly with the open contracts and
  their progress in one place. More generally, try other interfaces of the game to make the mod more readable.
- **Why:** notifications disappear after a few seconds; a player who was away (issue #1) or who missed one has no
  way to look it up in the game. The 0.1.1 fix (issue #1) only adds a catch-up summary notification when the game is loaded; its "and N more" cannot be
  expanded in the game (the docs point to `/received` in the client), which a history window would solve.
- **Constraint:** the mod has no window of its own today, and the game's interface crashes on malformed contract
  data, so this needs careful experiments (see how the game's own windows and the notification tab are built).

