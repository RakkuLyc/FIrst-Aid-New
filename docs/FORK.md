# Fork notes (Rakku's fork of First Aid New)

Own file of the fork (rule 6 of `CLAUDE.md`). The upstream's `README.md`, changelogs and `AGENTS.md` are not edited.

## State

- Fork: `RakkuLyc/FIrst-Aid-New` (`origin`); upstream: `maoruiQa/FIrst-Aid-New` (`upstream`).
- Cloned 2026-12-04 to `~/Projetos/first-aid-new`. `main` = upstream `main` = `891748c` (First Aid 1.3.6, 2026-11-21).
- Target module: `neoforge1.21.1` (NeoForge 21.1.219, Minecraft 1.21.1, Java 21).
- The fork is a personal modification of First Aid; diverging from the upstream is accepted (Rakku, 2026-12-04).
- Branch `fix/neoforge1.21.1-tickable-muffle` (1 commit, `55463ec`, 2026-11-21, by RakkuLyc: "Fix muffled tickable
  sounds never stopping on NeoForge 1.21.1", 33 lines added and 5 removed in `SuppressionFeedbackController.java`) is
  merged into `main` (merge commit `a442f78`, 2026-12-04). The same change is the open upstream PR 17
  (`maoruiQa/FIrst-Aid-New`). Not tested in the game.

## Specification of what the fork changes (current)

The code of `main` is the upstream's 1.3.6 plus the changes below (`neoforge1.21.1` only). The description of the mod
as read from the code is the Specification section of `CLAUDE.md`. When the fork changes behavior, numbers, items,
commands, configuration or network messages, describe the new state here (no history) and the change under "History".

- **The Hordes compatibility** (`common/compat/hordes/HordesCompat`, started from `FirstAid.init` next to `ParCoolCompat`;
  active only when the mod `hordes` is loaded): players get The Hordes' infection while First Aid is installed. The Hordes
  infects through `LivingDamageEvent.Post`, which never reaches a player because `LivingEntityDamageMixin` cancels
  `actuallyHurt` for players. `HordesCompat` listens to `FirstAidLivingDamageEvent` (priority `LOWEST`, cancelled events
  skipped) and repeats the checks of the standalone `hordes_firstaid_compat-1.0.0` mod (Modpack Apocalipse Zumbi), in
  order: server side; `InfectionConfig.enableMobInfection`; the direct damage entity is a `LivingEntity`;
  `InfectionData.INSTANCE.canCauseInfection(attacker)` and the player does not have `HordesInfection.INFECTED`;
  `canBeInfected(player)`; then `tryToInfect(player, attacker, source, damage)` with damage = max(0, sum of `currentHealth`
  of the 8 parts before - after). It uses reflection (like `ParCoolCompat`): The Hordes is not a build dependency, nothing
  is downloaded, and if a lookup fails it logs one warning and stays off. Checked against The Hordes 1.6.3f (class and
  method names read from the jar with `javap`). **The standalone `hordes_firstaid_compat` jar must be removed from the
  instance**: it still loads with this fork and the infection would be rolled twice. Log lines: "Enabled The Hordes
  compatibility ..." (this fork) vs "The Hordes x First Aid compat carregado ..." (the old jar; must be absent).
- **Maximum of the health command**: `/firstaid health <part> <value>` accepts 2 to **20** health points (2 points = 1
  heart; 20 = 10 hearts), the upstream accepts 2 to 12 (`MedicalSettingCommands`, `IntegerArgumentType.integer(2, 20)`).
  The config entries `maxHealth<Part>` (`FirstAidConfig`, `defineInRange(..., 2, Integer.MAX_VALUE)`) accept any value
  from 2, but `DamageablePart.setMaxHealth` clamps what the model applies: with `capMaxHealth` true (the default) to
  **20** points per part (the upstream: 12), with it false to 128. Absorption stays at 2 hearts (4 points) per part with
  `capMaxHealth` true (16 hearts with it false); unchanged. The first version of this change (`9b06078`) raised only the
  command, so the model still clamped to 12 (6 hearts) when `capMaxHealth` was true; fixed on 2026-12-05. The help text (`firstaid.tip.commands.health.detail`, `en_us.json` and `zh_cn.json`) says `<2-20>`.
  The health screen (`GuiHealthScreen`) draws numbers instead of hearts when a part has more than 8 hearts, i.e. above
  **16 points** (`HealthRenderUtils.drawAsString` with `allowSecondLine` true: slots > 8; `CommonUtils.drawsHealthAsText`:
  hearts > 8). The in-game HUD (`HUDHandler`, `allowSecondLine` false) switches at more than 12 hearts (24 points).
  Both are unchanged from the upstream. Confirmed in the game on 2026-12-05: the head with 20 points shows `20.0/20`
  on the screen. (An earlier version of this paragraph said 24 points for the screen: wrong, fixed 2026-12-05.) The upstream's `README.md` and `description.md` (line 343) still say 2–12: they are not edited (rule 6).
  The other 6 modules keep 12.

## History

| Date | Change | Why |
| --- | --- | --- |
| 2026-12-04 | Clone, `CLAUDE.md` with the adapted working rules, this file, `gh` default repository set to the fork. No code changed. | Start of the fork's own work. |
| 2026-12-04 | `tools/check_health_settings.py`: classpath joined with `os.pathsep` instead of `";"` (commit `3b12b34`). | The script failed on Linux; it is the test of the health command. |
| 2026-12-04 | Rakku authorized pushes to `origin` for good (rule 3 of `CLAUDE.md`); still never `upstream`, never force-push. | Removes the question after every commit; pushes only happen after the tests of the change. |
| 2026-12-04 | Merged `fix/neoforge1.21.1-tickable-muffle` into `main` (`a442f78`): `SuppressionFeedbackController` now wraps tickable sounds in `MuffledTickableSoundInstance`, which forwards `tick()` and `isStopped()`. | Muffled looping sounds were never stopped by the sound engine. Same change as upstream PR 17 (open). |
| 2026-12-04 | `tools/check_knockdown_mode.py`: classpath joined with `os.pathsep` instead of `";"` (lines 322 and 349). | The script failed on Linux; it is the test of the knockdown mode. |
| 2026-12-04 | `/firstaid health` maximum 12 → 20 in `neoforge1.21.1`; help text `<2-12>` → `<2-20>` in `en_us.json` and `zh_cn.json`; `tools/check_health_settings.py` now reads each module's own maximum from `MedicalSettingCommands` and checks that it is accepted and that maximum + 1 is refused (it used to hard-code 13 as invalid, which would fail for the new 20). | Rakku wants to set values like 20 on the head through the command. |
| 2026-12-05 | `DamageablePart.setMaxHealth`: the clamp used when `capMaxHealth` is true goes from 12 to 20 points (`neoforge1.21.1` only); the `capMaxHealth` text in `FirstAidConfig` and `en_us.json` says 10 hearts (20 points) instead of 6 hearts; `tools/check_health_settings.py` now also checks that the command maximum is applied with `capMaxHealth` on. | In the game (modpack instance) the head stayed at 6 hearts after the command limit was raised to 20: the model still clamped to 12. |
| 2026-12-05 | New `common/compat/hordes/HordesCompat` (+ one line in `FirstAid.init`) and `tools/check_hordes_compat.py`: The Hordes infection for players, folded in from the standalone `hordes_firstaid_compat` jar; reflection, `neoforge1.21.1` only. | Rakku wants the compatibility inside the fork instead of a separate jar. Design choices (embed; remove the old jar by hand; reflection) were Rakku's. |

## Testing

### How to run (on this machine)
- Build the target module: `cd neoforge1.21.1 && JAVA_HOME=/usr/lib/jvm/java-21-openjdk bash ./gradlew build --console=plain`.
- Static checks, from the repository root: `python -I tools/<script>.py`.

### Results of 2026-12-04 (baseline, `main` at `891748c`, Python 3.14, JDK 27 for the scripts)
- `neoforge1.21.1` build: BUILD SUCCESSFUL in 53 s, jar `firstaid-1.3.6+neoforge1.21.1.jar`; `git status` clean afterwards.
- PASS: `check_absorption`, `check_adrenaline_limits`, `check_damage_healing`, `check_pain_blur`,
  `check_suppression_parity`, `check_tinnitus` (each over its modules, as the script defines).
- FAIL, portability of the script: `check_health_settings` (`tools/check_health_settings.py:195`) and
  `check_knockdown_mode` (`tools/check_knockdown_mode.py:322,349`) join the Java classpath with `";"`, the Windows
  separator. Symptoms on Linux: `ClassNotFoundException: HealthSettingsCheck` and `package com.google.gson does not
  exist`. Not yet fixed (needs Rakku's go-ahead).
- Blocked: `check_forge_medical_modes` needs the Brigadier jar from a `forge1.20.1` Gradle build (Java 17; whether
  Gradle downloads it was not tested).
- Not run: the runtime probes `check_adrenaline_runtime`, `check_knockdown_runtime`, `check_tinnitus_runtime` (they call
  `cmd /c gradlew.bat`, `taskkill`, `powershell`; they do not run on Linux as they are). Also not run: `runClient` /
  `runServer` of `neoforge1.21.1`, and the build of the other 6 modules.

### Results of the health maximum change (2026-12-04)
- `check_health_settings.py`: PASS on the 7 modules (6 still at 12, `neoforge1.21.1` at 20). A copy of the script with the
  values fixed at 20 (accepted) and 21 (refused) passes for `neoforge1.21.1`, and **fails** with the command back at 12
  (negative control).
- The other static checks (`check_absorption`, `check_adrenaline_limits`, `check_damage_healing`,
  `check_suppression_parity`, `check_tinnitus`): output identical to the baseline; `check_pain_blur`: PASS.
- Build `neoforge1.21.1`: BUILD SUCCESSFUL; the jar's `MedicalSettingCommands.class` has `bipush 20` and its
  `en_us.json` says `<2-20>`.
- After the merge of the audio fix: build OK, the jar has `SuppressionFeedbackController$MuffledTickableSoundInstance`
  (`isStopped()`, `tick()`) and still `bipush 20` in `MedicalSettingCommands`; the 8 runnable static checks pass
  (`check_suppression_parity` included) and the 5 whose output was saved in the baseline are identical to it.
- **Not tested in the game** (rule 5 waits for Rakku): `/firstaid health head 20` on a world with the jar, the health
  screen with 20 points, and the value surviving a restart.

### Results of the `capMaxHealth` clamp change (2026-12-05)
- `check_health_settings.py`: the new assertion **failed** on `neoforge1.21.1` before the change (negative control) and
  passes on the 7 modules after it. The other 7 runnable static checks pass (`absorption`, `adrenaline_limits`,
  `damage_healing`, `pain_blur`, `suppression_parity`, `tinnitus`, `knockdown_mode`).
- Build `neoforge1.21.1`: BUILD SUCCESSFUL; `javap` of the jar's `DamageablePart.setMaxHealth` shows `bipush 20` twice
  and the jar's `en_us.json` says "capped at 10 hearts (20 points) per limb".
- **Not tested in the game** (rule 5 waits for Rakku): head at 10 hearts with `/firstaid health head 20` and `capMaxHealth`
  true, and how the health screen draws 10 hearts.

### Results of the Hordes compatibility (2026-12-05)
- `check_hordes_compat.py` (new): PASS. It compiles the production `HordesCompat.java` against Minecraft stubs and fake
  `net.smileycorp.hordes.*` classes with the real names, and checks: registered once at `LOWEST` only when `hordes` is
  loaded; each gate blocks (client side, `enableMobInfection` false, non-living or missing direct entity,
  `canCauseInfection` false, already infected, `canBeInfected` false, null `INSTANCE`); `INSTANCE` is read on every
  event; the `Entity` overload is used; `tryToInfect` gets (player, attacker, source, before - after), never negative; one
  warning and off after a failure; one warning and no listener when the Hordes classes are missing. Negative control:
  with the "already infected" gate removed the check fails (`already infected blocks`).
- The 8 other runnable static checks pass (`absorption`, `adrenaline_limits`, `damage_healing`, `pain_blur`,
  `suppression_parity`, `tinnitus`, `knockdown_mode`, `health_settings`). Build `neoforge1.21.1`: BUILD SUCCESSFUL; the jar
  has `common/compat/hordes/HordesCompat.class`.
- **Not tested in the game** (rule 5 waits for Rakku): infection of a player by a Hordes zombie with this jar and without
  the standalone compat jar; the log line; the damage value fed to `tryToInfect` was not compared with the old jar in
  play (same formula by reading its bytecode).

### Pending
1. Try `check_forge_medical_modes.py`: it needs the Brigadier jar from a `forge1.20.1` Gradle build (Java 17).
2. Decide whether to port the three runtime probes to Linux (`bash gradlew`, `os.kill`/process groups, no PowerShell;
   needs a graphical session).
3. Test `bash ./gradlew runClient` in `neoforge1.21.1` and record where `firstaid-server.toml` ends up.
4. Test the audio fix in the game (the looping sounds of the suppression/near-miss feedback must stop); it is merged
   but was not tested in the game.
5. Deepen the Specification of `CLAUDE.md` module part by part (damage distribution, debuffs, adrenaline, knockdown,
   network sync), after the weekly usage limit resets (2026-12-07 21:00).
