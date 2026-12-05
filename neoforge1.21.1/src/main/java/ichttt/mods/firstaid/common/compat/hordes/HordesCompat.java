package ichttt.mods.firstaid.common.compat.hordes;

import ichttt.mods.firstaid.FirstAid;
import ichttt.mods.firstaid.api.damagesystem.AbstractDamageablePart;
import ichttt.mods.firstaid.api.damagesystem.AbstractPlayerDamageModel;
import ichttt.mods.firstaid.api.event.FirstAidLivingDamageEvent;
import net.minecraft.core.Holder;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.common.ModConfigSpec;
import net.neoforged.neoforge.common.NeoForge;

import java.lang.reflect.Field;
import java.lang.reflect.Method;

/**
 * Soft-compat for The Hordes (mod id {@code hordes}): infection of players.
 * <p>
 * The Hordes infects through {@code LivingDamageEvent.Post}, which never reaches a player because FirstAid cancels
 * {@code actuallyHurt} for players ({@code LivingEntityDamageMixin}). This class repeats the checks of The Hordes' own
 * handler on {@link FirstAidLivingDamageEvent} instead. It follows the standalone {@code hordes_firstaid_compat}
 * mod, which must not be installed together with this one (the infection would be rolled twice).
 * <p>
 * Uses reflection so The Hordes is not a compile-time dependency. Checked against The Hordes 1.6.3f.
 */
public final class HordesCompat {
    private static final String MOD_ID = "hordes";
    private static final String INFECTION_CONFIG = "net.smileycorp.hordes.config.InfectionConfig";
    private static final String INFECTION_DATA = "net.smileycorp.hordes.infection.data.InfectionData";
    private static final String HORDES_INFECTION = "net.smileycorp.hordes.infection.HordesInfection";

    private static Field enableMobInfection;
    private static Field infectionDataInstance;
    private static Field infectedEffect;
    private static Method canCauseInfection;
    private static Method canBeInfected;
    private static Method tryToInfect;
    private static boolean failed;

    private HordesCompat() {
    }

    public static void init() {
        if (!ModList.get().isLoaded(MOD_ID)) {
            return;
        }
        try {
            enableMobInfection = Class.forName(INFECTION_CONFIG).getField("enableMobInfection");
            Class<?> dataClass = Class.forName(INFECTION_DATA);
            infectionDataInstance = dataClass.getField("INSTANCE");
            canCauseInfection = dataClass.getMethod("canCauseInfection", Entity.class);
            canBeInfected = dataClass.getMethod("canBeInfected", Entity.class);
            tryToInfect = dataClass.getMethod("tryToInfect", LivingEntity.class, LivingEntity.class, DamageSource.class, float.class);
            infectedEffect = Class.forName(HORDES_INFECTION).getField("INFECTED");
        } catch (ReflectiveOperationException | RuntimeException | LinkageError e) {
            FirstAid.LOGGER.warn("The Hordes detected, but FirstAid could not resolve its infection API; player infection stays off", e);
            return;
        }
        NeoForge.EVENT_BUS.addListener(EventPriority.LOWEST, HordesCompat::onFirstAidDamage);
        FirstAid.LOGGER.info("Enabled The Hordes compatibility (player infection through FirstAidLivingDamageEvent)");
    }

    private static void onFirstAidDamage(FirstAidLivingDamageEvent event) {
        if (failed) {
            return;
        }
        Player player = event.getEntity();
        if (player.level().isClientSide()) {
            return;
        }
        try {
            if (!Boolean.TRUE.equals(((ModConfigSpec.ConfigValue<?>) enableMobInfection.get(null)).get())) {
                return;
            }
            if (!(event.getSource().getDirectEntity() instanceof LivingEntity attacker)) {
                return;
            }
            // Read on every call: The Hordes assigns it on resource reload, and it may still be null.
            Object data = infectionDataInstance.get(null);
            if (data == null) {
                return;
            }
            @SuppressWarnings("unchecked")
            Holder<MobEffect> infected = (Holder<MobEffect>) infectedEffect.get(null);
            if (!(Boolean) canCauseInfection.invoke(data, attacker) || player.hasEffect(infected)) {
                return;
            }
            if (!(Boolean) canBeInfected.invoke(data, player)) {
                return;
            }
            tryToInfect.invoke(data, player, attacker, event.getSource(), damageApplied(event));
        } catch (ReflectiveOperationException | RuntimeException | LinkageError e) {
            failed = true;
            FirstAid.LOGGER.warn("The Hordes compatibility failed and is now disabled until restart", e);
        }
    }

    private static float damageApplied(FirstAidLivingDamageEvent event) {
        return Math.max(0F, totalHealth(event.getBeforeDamage()) - totalHealth(event.getAfterDamage()));
    }

    private static float totalHealth(AbstractPlayerDamageModel model) {
        float total = 0F;
        for (AbstractDamageablePart part : model) {
            total += part.currentHealth;
        }
        return total;
    }
}
