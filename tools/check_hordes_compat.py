"""Check HordesCompat (neoforge1.21.1): compiles the production class against small stubs.

The Minecraft/NeoForge classes are stubs; the The Hordes classes are fakes with the real names and signatures
(net.smileycorp.hordes.*, as read from The Hordes 1.6.3f), so the reflection in HordesCompat is really exercised.
Run from the repository root: python -I tools/check_hordes_compat.py
"""
import os
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
PRODUCTION = ROOT / "neoforge1.21.1/src/main/java/ichttt/mods/firstaid/common/compat/hordes/HordesCompat.java"

MC_STUBS = {
    "org/apache/logging/log4j/Logger.java": """package org.apache.logging.log4j;
import java.util.*;
public class Logger { public final List<String> infos=new ArrayList<>(), warns=new ArrayList<>();
  public void info(String m){infos.add(m);} public void warn(String m,Throwable t){warns.add(m);} public void warn(String m){warns.add(m);} }""",
    "ichttt/mods/firstaid/FirstAid.java": """package ichttt.mods.firstaid;
public class FirstAid { public static final org.apache.logging.log4j.Logger LOGGER=new org.apache.logging.log4j.Logger(); }""",
    "net/minecraft/core/Holder.java": "package net.minecraft.core; public interface Holder<T> {}",
    "net/minecraft/world/effect/MobEffect.java": "package net.minecraft.world.effect; public class MobEffect {}",
    "net/minecraft/world/entity/Entity.java": "package net.minecraft.world.entity; public class Entity {}",
    "net/minecraft/world/entity/EntityType.java": "package net.minecraft.world.entity; public class EntityType<T> {}",
    "net/minecraft/world/entity/LivingEntity.java": "package net.minecraft.world.entity; public class LivingEntity extends Entity {}",
    "net/minecraft/world/level/Level.java": "package net.minecraft.world.level; public class Level { public boolean clientSide; public boolean isClientSide(){return clientSide;} }",
    "net/minecraft/world/entity/player/Player.java": """package net.minecraft.world.entity.player;
import java.util.*; import net.minecraft.core.Holder; import net.minecraft.world.effect.MobEffect; import net.minecraft.world.level.Level;
public class Player extends net.minecraft.world.entity.LivingEntity { public Level level=new Level(); public Set<Object> effects=new HashSet<>();
  public Level level(){return level;} public boolean hasEffect(Holder<MobEffect> e){return effects.contains(e);} }""",
    "net/minecraft/world/damagesource/DamageSource.java": """package net.minecraft.world.damagesource;
public class DamageSource { public net.minecraft.world.entity.Entity direct; public net.minecraft.world.entity.Entity getDirectEntity(){return direct;} }""",
    "net/neoforged/bus/api/Event.java": "package net.neoforged.bus.api; public class Event {}",
    "net/neoforged/bus/api/EventPriority.java": "package net.neoforged.bus.api; public enum EventPriority { HIGHEST, LOWEST }",
    "net/neoforged/bus/api/IEventBus.java": """package net.neoforged.bus.api;
import java.util.*; import java.util.function.Consumer;
public class IEventBus { public final List<Consumer<?>> listeners=new ArrayList<>(); public EventPriority priority;
  public <T extends Event> void addListener(EventPriority p, Consumer<T> c){priority=p; listeners.add(c);} }""",
    "net/neoforged/neoforge/common/NeoForge.java": "package net.neoforged.neoforge.common; public class NeoForge { public static final net.neoforged.bus.api.IEventBus EVENT_BUS=new net.neoforged.bus.api.IEventBus(); }",
    "net/neoforged/neoforge/common/ModConfigSpec.java": "package net.neoforged.neoforge.common; public class ModConfigSpec { public static class ConfigValue<T> { public T v; public ConfigValue(T v){this.v=v;} public T get(){return v;} } }",
    "net/neoforged/fml/ModList.java": "package net.neoforged.fml; public class ModList { public static boolean loaded; static ModList I=new ModList(); public static ModList get(){return I;} public boolean isLoaded(String id){return loaded && id.equals(\"hordes\");} }",
    "ichttt/mods/firstaid/api/damagesystem/AbstractDamageablePart.java": "package ichttt.mods.firstaid.api.damagesystem; public class AbstractDamageablePart { public float currentHealth; public AbstractDamageablePart(float h){currentHealth=h;} }",
    "ichttt/mods/firstaid/api/damagesystem/AbstractPlayerDamageModel.java": """package ichttt.mods.firstaid.api.damagesystem;
import java.util.*;
public class AbstractPlayerDamageModel implements Iterable<AbstractDamageablePart> { public List<AbstractDamageablePart> parts=new ArrayList<>();
  public AbstractPlayerDamageModel(float... h){for(float f:h)parts.add(new AbstractDamageablePart(f));} public Iterator<AbstractDamageablePart> iterator(){return parts.iterator();} }""",
    "ichttt/mods/firstaid/api/event/FirstAidLivingDamageEvent.java": """package ichttt.mods.firstaid.api.event;
import ichttt.mods.firstaid.api.damagesystem.AbstractPlayerDamageModel; import net.minecraft.world.damagesource.DamageSource; import net.minecraft.world.entity.player.Player;
public class FirstAidLivingDamageEvent extends net.neoforged.bus.api.Event { Player p; AbstractPlayerDamageModel after, before; DamageSource s;
  public FirstAidLivingDamageEvent(Player p, AbstractPlayerDamageModel after, AbstractPlayerDamageModel before, DamageSource s, float left){this.p=p;this.after=after;this.before=before;this.s=s;}
  public Player getEntity(){return p;} public DamageSource getSource(){return s;} public AbstractPlayerDamageModel getAfterDamage(){return after;} public AbstractPlayerDamageModel getBeforeDamage(){return before;} }""",
}

HORDES_STUBS = {
    "net/smileycorp/hordes/config/InfectionConfig.java": "package net.smileycorp.hordes.config; public class InfectionConfig { public static net.neoforged.neoforge.common.ModConfigSpec.ConfigValue<Boolean> enableMobInfection=new net.neoforged.neoforge.common.ModConfigSpec.ConfigValue<>(true); }",
    "net/smileycorp/hordes/infection/HordesInfection.java": "package net.smileycorp.hordes.infection; public class HordesInfection { public static final net.minecraft.core.Holder<net.minecraft.world.effect.MobEffect> INFECTED=new net.minecraft.core.Holder<>(){}; }",
    "net/smileycorp/hordes/infection/data/InfectionData.java": """package net.smileycorp.hordes.infection.data;
import net.minecraft.world.entity.*; import net.minecraft.world.damagesource.DamageSource;
public class InfectionData { public static InfectionData INSTANCE=new InfectionData();
  public boolean causeOk=true, beOk=true, throwOnInfect; public int calls, typeOverloadCalls; public Object[] last;
  public boolean canCauseInfection(EntityType<?> t){typeOverloadCalls++; return true;}
  public boolean canCauseInfection(Entity e){return causeOk;} public boolean canBeInfected(Entity e){return beOk;}
  public void tryToInfect(LivingEntity v, LivingEntity a, DamageSource s, float d){ if(throwOnInfect) throw new IllegalStateException("boom"); calls++; last=new Object[]{v,a,s,d}; } }""",
}

MAIN = """
import net.minecraft.world.entity.*; import net.minecraft.world.entity.player.Player; import net.minecraft.world.damagesource.DamageSource;
import net.neoforged.fml.ModList; import net.neoforged.neoforge.common.NeoForge;
import ichttt.mods.firstaid.FirstAid; import ichttt.mods.firstaid.api.damagesystem.*; import ichttt.mods.firstaid.api.event.*;
import ichttt.mods.firstaid.common.compat.hordes.HordesCompat;
import net.smileycorp.hordes.infection.data.InfectionData; import net.smileycorp.hordes.infection.HordesInfection; import net.smileycorp.hordes.config.InfectionConfig;
public class Main {
  static void check(boolean ok,String what){ if(!ok) throw new AssertionError(what); }
  static void fire(Player p, Entity attacker, float before, float after){
    DamageSource s=new DamageSource(); s.direct=attacker;
    var l=(java.util.function.Consumer<FirstAidLivingDamageEvent>) NeoForge.EVENT_BUS.listeners.get(0);
    l.accept(new FirstAidLivingDamageEvent(p,new AbstractPlayerDamageModel(after,0),new AbstractPlayerDamageModel(before,0),s,0));
  }
  public static void main(String[] a){
    var log=FirstAid.LOGGER; var bus=NeoForge.EVENT_BUS;
    ModList.loaded=false; HordesCompat.init();
    check(bus.listeners.isEmpty() && log.infos.isEmpty() && log.warns.isEmpty(),"Hordes not loaded: nothing registered");
    ModList.loaded=true; HordesCompat.init();
    check(bus.listeners.size()==1 && bus.priority==net.neoforged.bus.api.EventPriority.LOWEST,"registered once at LOWEST");
    check(log.infos.size()==1 && log.warns.isEmpty(),"one info line");
    var data=InfectionData.INSTANCE; var attacker=new LivingEntity(); var player=new Player();
    fire(player,attacker,20f,14f);
    check(data.calls==1,"positive control infects"); check(data.typeOverloadCalls==0,"Entity overload, not EntityType");
    check(data.last[0]==player && data.last[1]==attacker && ((DamageSource)data.last[2]).direct==attacker && (float)data.last[3]==6f,"arguments and damage 20-14");
    fire(player,attacker,10f,14f); check(data.calls==2 && (float)data.last[3]==0f,"damage never negative");
    // each gate must block
    player.level.clientSide=true; fire(player,attacker,20f,14f); player.level.clientSide=false; check(data.calls==2,"client side blocks");
    InfectionConfig.enableMobInfection.v=false; fire(player,attacker,20f,14f); InfectionConfig.enableMobInfection.v=true; check(data.calls==2,"enableMobInfection false blocks");
    fire(player,new Entity(),20f,14f); check(data.calls==2,"non-living direct entity blocks");
    fire(player,null,20f,14f); check(data.calls==2,"no direct entity blocks");
    data.causeOk=false; fire(player,attacker,20f,14f); data.causeOk=true; check(data.calls==2,"canCauseInfection false blocks");
    player.effects.add(HordesInfection.INFECTED); fire(player,attacker,20f,14f); player.effects.clear(); check(data.calls==2,"already infected blocks");
    data.beOk=false; fire(player,attacker,20f,14f); data.beOk=true; check(data.calls==2,"canBeInfected false blocks");
    InfectionData.INSTANCE=null; fire(player,attacker,20f,14f); InfectionData.INSTANCE=data; check(data.calls==2,"null INSTANCE is skipped without error");
    var fresh=new InfectionData(); InfectionData.INSTANCE=fresh; fire(player,attacker,20f,14f); check(fresh.calls==1 && data.calls==2,"INSTANCE is read on every event");
    InfectionData.INSTANCE=data; fire(player,attacker,20f,14f); check(data.calls==3,"control after gates");
    data.throwOnInfect=true; fire(player,attacker,20f,14f); check(log.warns.size()==1,"failure logs one warning");
    data.throwOnInfect=false; fire(player,attacker,20f,14f); check(data.calls==3,"disabled after a failure");
    System.out.println("ok");
  }
}
"""


MISSING = """
import net.neoforged.fml.ModList; import net.neoforged.neoforge.common.NeoForge; import ichttt.mods.firstaid.FirstAid;
import ichttt.mods.firstaid.common.compat.hordes.HordesCompat;
public class MissingMain { public static void main(String[] a){
  var log=FirstAid.LOGGER; ModList.loaded=true; HordesCompat.init();
  if(!NeoForge.EVENT_BUS.listeners.isEmpty()) throw new AssertionError("no listener without the Hordes classes");
  if(log.warns.size()!=1 || !log.infos.isEmpty()) throw new AssertionError("one warning, no info");
  System.out.println("missing ok"); } }
"""


def write(base, files):
    for rel, text in files.items():
        path = base / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def main():
    work = pathlib.Path(tempfile.mkdtemp(prefix="firstaid-hordes-"))
    mc, hordes, out_a, out_b = work / "mc", work / "hordes", work / "out_a", work / "out_b"
    for d in (out_a, out_b):
        d.mkdir()
    write(mc, MC_STUBS)
    write(hordes, HORDES_STUBS)
    (work / "Main.java").write_text(MAIN, encoding="utf-8")
    (work / "MissingMain.java").write_text(MISSING, encoding="utf-8")
    base = [str(p) for p in mc.rglob("*.java")] + [str(PRODUCTION)]
    hordes_src = [str(p) for p in hordes.rglob("*.java")]
    run = lambda cmd: subprocess.run(cmd, check=True)
    run(["javac", "-proc:none", "-d", str(out_a)] + base + [str(work / "Main.java")] + hordes_src)
    run(["java", "-cp", str(out_a), "Main", "normal"])
    run(["javac", "-proc:none", "-d", str(out_b)] + base + [str(work / "MissingMain.java")])
    run(["java", "-cp", str(out_b), "MissingMain"])
    print("neoforge1.21.1: HordesCompat gates, arguments, null INSTANCE, failure handling PASS")


if __name__ == "__main__":
    sys.exit(main())
