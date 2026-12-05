# Working rules of this project (mandatory)

This is Rakku's fork (`RakkuLyc/FIrst-Aid-New`) of First Aid New by maoruiQa, itself a multi-loader port of ichttt's
First Aid. The rules below are the rules of his AMC mod, adapted here after reading the code and the tools. `AGENTS.md`
(the upstream author's repository guidelines) still applies, with the Linux exceptions in "Build and run on this
machine". Never edit `AGENTS.md`, `README.md`, the `*changelog.md` files or `description.md` unless Rakku asks for a
change meant for upstream: they are the author's files, and editing them makes every merge from upstream conflict.

1. **Ask along the way**: before any relevant change, ask. Do not decide design, behavior, priorities or style alone.
   When there is more than one solution, present the options and ask. Also ask before touching a module other than
   `neoforge1.21.1` and before anything that leaves this machine other than a push to `origin` (rule 3).
2. **Build a `.jar` after every small or medium change**, in the target module `neoforge1.21.1` only (Rakku's choice,
   2026-12-04; the upstream ports every fix to 7 modules, the fork does not unless asked). Always say when the jar is
   ready and exactly what changed in it. Do not pile up big changes. Do not bump `mod_version` in `gradle.properties`
   without asking, and do not commit jars to `release/` (the upstream does; the fork does not unless asked).
3. **GitHub**: version all progress and push it to `origin` (the fork) with `git`/`gh`. Frequent commits, one clear
   action per commit, imperative subject (the upstream's style: `Fix unconscious recovery and collapse handling`). After
   each testable jar, update the fork. A clean history.
   - **Standing authorization (Rakku, 2026-12-04, "para sempre")**: pushing commits of `main` to `origin` needs no
     further question, after the tests of the change have run. It covers only `origin`; it does not cover `upstream`,
     force-push, rewriting published history, or deleting branches (ask for those). Say in the report that the push was
     done and which commits went.
   - **Never push to, or open a PR or issue on, `upstream` (maoruiQa)** unless Rakku asks explicitly for that one
     action. `gh repo set-default` was set to `RakkuLyc/FIrst-Aid-New` on 2026-12-04 (it defaulted to the upstream); if
     `gh repo set-default --view` ever shows `maoruiQa/...`, stop and fix it before any `gh pr` or `gh issue`.
   - Sync with upstream by `git fetch upstream` + `git merge upstream/main`; never rebase or force-push `main`.
   - `CLAUDE.md` and `docs/FORK.md` belong to the fork: keep them out of any change meant for upstream.
   - **The fork is a personal modification of First Aid** (Rakku, 2026-12-04): diverging from upstream is accepted, and
     fixes are not kept waiting for upstream to take them. The audio fix `fix/neoforge1.21.1-tickable-muffle` (commit
     `55463ec`, `SuppressionFeedbackController`: muffled tickable sounds never stopped) is merged into `main`
     (`a442f78`); upstream PR 17 with the same change is still open. If upstream merges it, `git merge upstream/main`
     should absorb the same lines.
4. **Iterative**: small, testable steps. At the end of each stage: a summary of what was done, what changed in the jar
   and the recommended next step.
5. **Do not move on to the next feature before the user has tested and approved the current one** (in the game, with
   the jar).
6. **Documentation always up to date**: with every change to behavior, numbers, items, commands, configuration,
   network or tests, update in the **same commit** `docs/FORK.md` (current specification of what the fork changes,
   history of changes: what it was, when and why, and the results of the latest test runs) and, when the Specification
   below went out of date, this file. The values come from the code and the tests, never from memory. In the summary of
   the stage, say which documents were updated. The upstream's `README.md`/changelogs are not updated (see above).
7. **Regression battery** (replaces the AMC world fingerprint; this repository has no `src/test` and no committed
   GameTest). The checks are `tools/check_*.py`: each compiles the production source of the modules against small
   Minecraft stubs (real Brigadier/Gson where needed) and asserts behavior. Run them with `python -I tools/<name>.py`
   from the repository root. In a change that must not alter behavior, every check that passed in the baseline below
   still passes, with the same output. In a change that alters behavior on purpose, update the check in the same
   commit and say so in the commit message. The checks loop over all 7 modules and some compare modules with each
   other (`check_suppression_parity.py`; "ok for 7 modules" in `check_adrenaline_limits.py`): a change only in
   `neoforge1.21.1` can make such a check fail because the modules now differ. Report that to Rakku; do not weaken the
   check on your own.

## Build and run on this machine (verified 2026-12-04)

- Linux (CachyOS). Each module is its own Gradle project; there is no root build. `gradlew` is stored in Git with mode
  `100644` (the upstream works on Windows), so `./gradlew` fails: call it with `bash`, and do not `chmod` it
  (`core.fileMode` is true, the mode change would show as a diff).
- Build: `cd neoforge1.21.1 && JAVA_HOME=/usr/lib/jvm/java-21-openjdk bash ./gradlew build --console=plain` → jar in
  `neoforge1.21.1/build/libs/firstaid-<mod_version>.jar`. First run: BUILD SUCCESSFUL in 53 s, Git stayed clean
  (`build/`, `.gradle/` and `run/` are ignored by the module's `.gitignore`).
- Java: the module wants 21 (`java.toolchain` 21; installed: `/usr/lib/jvm/java-21-openjdk`). The system default is
  Java 27 (`/usr/lib/jvm/java-27-openjdk`); building with it was not tested, so keep setting `JAVA_HOME` to 21. The
  other modules want Java 17 (`forge1.20.1`) and 25 (`*26.2`, `*26.3`), not installed here; `forge1.20.1`,
  `neoforge26.2` and `neoforge26.3` have the foojay resolver in `settings.gradle` (it may download the JDK, not tested),
  the Fabric modules do not declare it.
- Dev client / server of the module: `bash ./gradlew runClient` and `bash ./gradlew runServer` (`--nogui`) in
  `neoforge1.21.1` (defined in `build.gradle`; not run on this machine yet). The task `gameTestServer` is defined in
  `build.gradle` (it crashes when no GameTest is registered, per its own comment), and there are no GameTests in the
  source.
- The `.github/workflows/build.yml` of each module is the upstream's CI template; the fork does not rely on it.

## Debug and verification tools

- **Static checks** (`tools/check_*.py`, portable, no game needed). Baseline of 2026-12-04 on `main` at `891748c`
  (upstream 1.3.6), run with `python -I` under Python 3.14 and JDK 27:

  | Script | Covers | Result |
  | --- | --- | --- |
  | `check_absorption.py` | shield/absorption HUD, half hearts, config modes, protocol 7.1 (Forge) | PASS |
  | `check_adrenaline_limits.py` | `adrenalineMaxLevel`, attack gain/cooldown/hold, config keys, commands, translations | PASS |
  | `check_damage_healing.py` | overflow, per-point randomness, fractional damage, healing conservation | PASS |
  | `check_pain_blur.py` | blur transitions, post-effect wiring | PASS |
  | `check_suppression_parity.py` | Fabric vs NeoForge suppression draw calls | PASS |
  | `check_tinnitus.py` | tinnitus fade, cancellation, triggers | PASS |
  | `check_health_settings.py` | `/firstaid` health commands | FAIL on Linux in the baseline (`";"` classpath at line 195); fixed in `3b12b34`: PASS on the 7 modules |
  | `check_knockdown_mode.py` | knockdown always/chance/never and its notice | FAIL on Linux in the baseline (`";"` classpath at lines 322 and 349); fixed on 2026-12-04: PASS on the 7 modules |
  | `check_hordes_compat.py` | `HordesCompat` (neoforge1.21.1 only; added 2026-12-05, not in the 2026-12-04 baseline) | PASS |
  | `check_forge_medical_modes.py` | Forge medical modes | Blocked: "Brigadier not cached; build forge1.20.1 with its Gradle wrapper first" (needs Java 17, not tested here) |

  The two failures were portability bugs of the scripts, not of the mod (confirmed from the error text and the lines
  above). `check_health_settings.py` was fixed on 2026-12-04 (`os.pathsep`, commit `3b12b34`; it now also reads each
  module's own maximum of `/firstaid health`, so it follows the fork's 20 in `neoforge1.21.1` and the 12 of the other
  modules). `check_knockdown_mode.py` was fixed the same way on 2026-12-04 (PASS on the 7 modules). Only
  `check_forge_medical_modes.py` is still blocked (see `docs/FORK.md`).
- **Runtime probes** (`tools/check_adrenaline_runtime.py`, `check_knockdown_runtime.py`, `check_tinnitus_runtime.py`
  with `AdrenalineRuntimeProbe.java`, `KnockdownRuntimeProbe.java`, `TinnitusRuntimeProbe.java`): launch real dev
  clients/servers, attach a Java agent to the running JVM (needs `java`, `javac`, `jar`) and drive the game: commands,
  damage events, config persistence, screenshots; results go to each module's `build/`. They call `cmd /c gradlew.bat`,
  `taskkill`, `powershell` and `CREATE_NO_WINDOW`, so **they do not run on Linux as they are** (read from the source,
  not executed). Do not run them here without porting them (ask first); say "not tested" in the report meanwhile.
- **In-game debug commands** (op level 2): `/damagePart <PART> <amount> [nodebuff]` (parts `HEAD`, `LEFT_ARM`,
  `LEFT_LEG`, `LEFT_FOOT`, `BODY`, `RIGHT_ARM`, `RIGHT_LEG`, `RIGHT_FOOT`; `DebugDamageCommand`) damages one body part;
  `/firstaid ...` changes the server settings; `/firstaid reset` (`resetSettings`), `/firstaid health ...`,
  `/firstaid addiction gain ...` and `/firstaid crafting yield|durability ...` are in `MedicalSettingCommands`.
  Settings are written to `firstaid-server.toml` by the commands and by the loader's config watcher (see the comment at
  `FirstAidConfig.java:56`); where that file ends up for a given run was not checked.
- **Existing validation report**: `docs/client-lifecycle-validation.md` (2026-10-09, in Chinese, by the upstream
  author): world exit/rejoin lifecycle on the 7 modules, and the `-XX:StackShadowPages=32` fix in `fabric26.3`.
- **Logs**: the Gradle output on the console for a build; the game logs of `runClient`/`runServer` go under the
  module's `run/` (not run on this machine yet, so not verified which files). A build log tracked by the upstream, `neoforge1.21.1/build-neoforge1.21.1.log`, is theirs: do not
  edit it.

## Project

First Aid New (mod id `firstaid`, package `ichttt.mods.firstaid`, GitHub repository `RakkuLyc/FIrst-Aid-New`, fork of
`maoruiQa/FIrst-Aid-New`, local folder `~/Projetos/first-aid-new`), GPL-3.0 (`LICENSE`), upstream version 1.3.6
(`mod_version` `1.3.6+neoforge1.21.1`). A mod that replaces the vanilla health bar with locational health, injury
debuffs, timed medicine, unconsciousness/knockdown and rescue, adrenaline, opioid addiction and client feedback (pain,
heartbeat, tinnitus, suppression). Originally ichttt's First Aid; this port is by maoruiQa (all 83 commits of `main`
are his on 2026-12-04; history in `git log`). The upstream releases 7 maintained builds: `forge1.20.1`, `fabric1.21.1`, `neoforge1.21.1`,
`fabric26.2`, `neoforge26.2`, `fabric26.3`, `neoforge26.3`; `*1.21.11-legacy` and `*26.1` are legacy-only (not
maintained). **The fork's target module is `neoforge1.21.1`** (NeoForge `21.1.219`, Minecraft `1.21.1`, accepted range
`[1.21.1,1.21.4]`, Java 21). The page for players is the upstream's `README.md`; the extension API is in
`docs/firstaid-extension-api.md` (+ `-neoforge.md`, `-fabric.md`, `-forge1.20.1.md`); what the fork changed is in
`docs/FORK.md`.

## Specification (current, `neoforge1.21.1`, as read from the code on 2026-12-04)

This is a compact first pass (Rakku's choice: deepen it module by module later). It lists only what was read in the
code; behavior numbers not listed here are not yet specified.

### Code layout (`neoforge1.21.1/src/main/java/ichttt/mods/firstaid`, 137 Java files under `src`, 133 of them under `ichttt/`)
- `FirstAid` (`@Mod`, `MODID` `firstaid`; registers the SERVER, COMMON and CLIENT configs) and `FirstAidConfig`
  (`ModConfigSpec`; the values changed by commands are in `commandValues`, written under the server config).
- `api/`: the public surface (`AbstractDamageablePart`, `AbstractPlayerDamageModel`, `AbstractPartHealer`,
  `IDebuff`/`IDebuffBuilder`, `IDamageDistributionAlgorithm`/`Target`, `EnumPlayerPart`, `EnumDebuffSlot`,
  `FirstAidLivingDamageEvent`, `HealingItemApiHelper`, `ItemHealing`, `PartHealingContext`, `ItemMedicine`,
  `MedicineUseContext`, `MedicineStatusContext`, `MedicineStatusDisplay`). Third parties may depend only on
  `ichttt.mods.firstaid.api.*`, never on `common.*`.
- `common/`: `damagesystem/` (`PlayerDamageModel`, `DamageablePart`, `PartHealer`, `debuff/`, `distribution/`),
  `items/` (`ItemMorphine`, `ItemPainkillers`, `ItemMorphineInjector`, `ItemAdrenalineInjector`), `network/`,
  `registries/`, `potion/`, `compat/` (`parcool`, `playerrevive`, `hordes`), `FirstAidCommand`, `DebugDamageCommand`,
  `MedicalSettingCommands`, `KnockdownCommands`/`KnockdownRules`/`KnockdownNotices`, `EventHandler`.
- `client/`: HUD and GUI (`HUDHandler`, `gui/GuiHealthScreen`, `FirstaidIngameGui`), pain visuals
  (`PainVisualEffectsController`, `PostChainUniforms`), sound controllers (heartbeat, tinnitus, healing), suppression
  (`SuppressionFeedbackController`, `ProjectileNearMissDetector`), `StatusEffectLayer`, `tutorial/`.
- `mixin/` (listed in `firstaid.mixins.json`): `LivingEntityDamageMixin`, `LivingEntityHealthMixin`, `FoodDataMixin`,
  `PlayerDimensionsMixin`, `PoisonMobEffectMixin`, `RegenerationMobEffectMixin`, `ProjectileMixin`,
  `ThrownEnderpearlMixin`, `RecipeManagerMixin`, and in `mixin/client/` the game-renderer, player-renderer and
  post-chain ones.
- `src/main/java/net/minecraftforge/...` (4 small classes: `INBTSerializable`, `LazyOptional`, `NetworkDirection`,
  `NetworkEvent`) are own implementations in Forge's package names (apparently so the code shared with the Forge
  module compiles; not verified), not NeoForge classes.
- Resources: `src/main/resources/{assets,data,firstaid.mixins.json,META-INF/accesstransformer.cfg}`; generated data
  goes to `src/generated/resources` when used.

### Body and health
- 8 parts (`EnumPlayerPart`): `HEAD`, `LEFT_ARM`, `LEFT_LEG`, `LEFT_FOOT`, `BODY`, `RIGHT_ARM`, `RIGHT_LEG`,
  `RIGHT_FOOT`. Default maximum health per part: head 4, arms 4, legs 4, feet 4, body 6 (`healthEntry` in
  `FirstAidConfig.Server`, "Damage System"); `causeDeathHead` and `causeDeathBody` default to true.
- Settings that shape it (all in `FirstAidConfig`, defaults as read): `allowNaturalRegeneration` false,
  `allowOtherHealingItems` true, `sleepHealPercentage` 0.07, `naturalRegenMode` `LIMITED` (enum `OFF`, `LIMITED`,
  `LIMITED2`, `FULL`), `naturalRegenStrategy` `CRITICAL` (or `RANDOM`), `scaleMaxHealth` and `capMaxHealth` true,
  `vanillaHealthCalculation` `AVERAGE_ALL`, `useFriendlyRandomDistribution` true, `armorEnchantmentMode`
  `LOCAL_ENCHANTMENTS`.
- Injury debuffs: `injuryDebuffMode` `NORMAL` (or `LOW`, `OFF`), with the `lowInjuryDebuff*Scale` values and the list
  `injuryDebuffOverrides`.

### Medicine, adrenaline, addiction, knockdown
- Items (`assets/models/item`): `bandage`, `plaster`, `painkillers`, `morphine`, `morphine_injector`,
  `adrenaline_injector`, `defibrillator` (registered in `RegistryObjects`, with the creative tab `main_tab`). Mob
  effects there: `morphine`, `painkiller`, `adrenaline_speed`, `adrenaline_attack_speed`, `adrenaline_strength` (+0.6
  attack damage), `addiction_increase`, `addiction_ultra_increase`, `addiction_decrease` and `addiction` (withdrawal).
- `medicineEffectMode` `REALISTIC` (or `ASSISTED` 0.5, `CASUAL` 0.25 of the timing), `medicineTimingMultiplier` 1.0,
  activation delays and use durations as configured; craft yields/uses per item (`bandageCraftYield` 4,
  `plasterCraftYield` 4, `painkillersCraftYield` 2, `morphineCraftYield` 1, `morphineInjectorCraftUses` 2,
  `adrenalineInjectorCraftUses` 4, `defibrillatorCraftUses` 3).
- Adrenaline (1.3.6): `adrenalineMaxLevel` 0–5 (default 5), `adrenalineAttackGainMultiplier` 0–2 (1.0),
  `adrenalineAttackCooldownTicks` 0–200 (0), `adrenalineAttackHoldTicks` 0–200 (40), encounter ranges
  (`encounterSightRange` 16, `encounterThreatRange` 12), post-adrenaline fatigue; hits in the same tick count once.
- Knockdown: `knockdownMode` `CHANCE` (or `ALWAYS`, `NEVER`) and `knockdownOverflowCoefficient`; rescue wake-up
  (`rescueWakeUpEnabled` true), `criticalCrawlEnabled` true, `addictionEnabled` true.

### Commands, network and config
- `/firstaid ...` (op 2; literals read in `FirstAidCommand`, `MedicalSettingCommands`, `KnockdownCommands`:
  `pain`, `adrenaline`, `medicineeffect`, `injurydebuff`, `naturalregen`, `randomdamage`, `knockdown`, `addiction`,
  `crafting`, `durability`, `health` (2 to 20 points per part in the fork, 12 upstream), `reset`, `commandtips`, among
  others), `/damagePart` (op 2, debug) and the
  client-side `/firstaid tinnitus` (`on`, `off`, `duration`; `TinnitusCommands`).
- Network (`SimpleFirstAidChannel`, registrar version `"2"`): to server `MessageApplyHealingItem`,
  `MessageClientRequest`; to client `MessageSyncDamageModel`, `MessageSyncCommandSettings`, `MessageKnockdownNotice`
  (others exist in `common/network/`). The upstream says the 1.3.6 protocol is unchanged from 1.3.5 (Forge `7.1`); a
  change to the messages must be recorded in `docs/FORK.md`.
- Configs: SERVER (`firstaid-server.toml`, synced settings and the ones the commands change), COMMON and CLIENT (`FirstAidConfig.Client`;
  what each one holds was not read yet).
