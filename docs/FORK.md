# Fork notes (Rakku's fork of First Aid New)

Own file of the fork (rule 6 of `CLAUDE.md`). The upstream's `README.md`, changelogs and `AGENTS.md` are not edited.

## State

- Fork: `RakkuLyc/FIrst-Aid-New` (`origin`); upstream: `maoruiQa/FIrst-Aid-New` (`upstream`).
- Cloned 2026-12-04 to `~/Projetos/first-aid-new`. `main` = upstream `main` = `891748c` (First Aid 1.3.6, 2026-11-21).
- Target module: `neoforge1.21.1` (NeoForge 21.1.219, Minecraft 1.21.1, Java 21).
- Branches only in the fork: `fix/neoforge1.21.1-tickable-muffle` (1 commit, `55463ec`, 2026-11-21, by RakkuLyc:
  "Fix muffled tickable sounds never stopping on NeoForge 1.21.1", 33 lines added and 5 removed in
  `SuppressionFeedbackController.java`). Not merged into `main`; not tested on this machine.

## Specification of what the fork changes (current)

Nothing yet: the code of `main` is the upstream's 1.3.6. The description of the mod as read from the code is the
Specification section of `CLAUDE.md`. When the fork changes behavior, numbers, items, commands, configuration or
network messages, describe the new state here (no history) and the change under "History".

## History

| Date | Change | Why |
| --- | --- | --- |
| 2026-12-04 | Clone, `CLAUDE.md` with the adapted working rules, this file, `gh` default repository set to the fork. No code changed. | Start of the fork's own work. |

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

### Pending
1. Port the two `";"` classpaths to `os.pathsep` (small, own commit) so `check_health_settings` and
   `check_knockdown_mode` can run on Linux.
2. Decide whether to port the three runtime probes to Linux (`bash gradlew`, `os.kill`/process groups, no PowerShell;
   needs a graphical session).
3. Test `bash ./gradlew runClient` in `neoforge1.21.1` and record where `firstaid-server.toml` ends up.
4. Review and test the branch `fix/neoforge1.21.1-tickable-muffle` before deciding whether to merge it.
5. Deepen the Specification of `CLAUDE.md` module part by part (damage distribution, debuffs, adrenaline, knockdown,
   network sync), after the weekly usage limit resets (2026-12-07 21:00).
