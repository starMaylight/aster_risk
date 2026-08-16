package net.mcreator.asterrisk.item.armor;

import net.mcreator.asterrisk.util.TooltipHelper;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;

import javax.annotation.Nullable;
import java.util.List;

/**
 * Eclipse Armor - 日蝕セット（最終装備）
 */
public class EclipseArmorItem extends ArmorItem {
    
    private static final EclipseArmorMaterial MATERIAL = new EclipseArmorMaterial();
    
    public EclipseArmorItem(Type type, Properties properties) {
        super(MATERIAL, type, properties.fireResistant());
    }
    
    private static final EquipmentSlot[] ARMOR_SLOTS = {
        EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET
    };

    /**
     * 装備中のスロットにある部位だけに効果を適用する。
     *
     * 以前は inventoryTick から呼んでいたが、Inventory#tick はメインインベントリの
     * 36スロットしか回さないため、着用中の防具には一度も届かず、逆に「持っているだけ」の
     * 防具に部位効果が乗っていた。ArmorSetBonusHandler の毎tick処理から呼ぶ。
     */
    public static void applyEquippedEffects(Player player) {
        int pieces = 0;
        for (EquipmentSlot slot : ARMOR_SLOTS) {
            if (player.getItemBySlot(slot).getItem() instanceof EclipseArmorItem armor) {
                armor.applyPieceBonus(player);
                pieces++;
            }
        }
        if (pieces == ARMOR_SLOTS.length) {
            applyFullSetBonus(player);
        }
    }

    /**
     * 蝕セットをフル装備しているか（着用スロットのみを見る）
     */
    public static boolean hasFullSet(Player player) {
        for (EquipmentSlot slot : ARMOR_SLOTS) {
            if (!(player.getItemBySlot(slot).getItem() instanceof EclipseArmorItem)) {
                return false;
            }
        }
        return true;
    }

    private static void applyFullSetBonus(Player player) {
        // フルセットボーナス：周囲の敵にデバフ
        if (player.tickCount % 40 == 0) {
            AABB area = player.getBoundingBox().inflate(8.0D);
            List<LivingEntity> entities = player.level().getEntitiesOfClass(LivingEntity.class, area,
                e -> e != player && e.isAlive() && !(e instanceof Player));
            
            for (LivingEntity target : entities) {
                target.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 60, 0, false, false));
                target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 60, 0, false, false));
            }
        }
        
        // 耐性UP
        player.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 40, 1, false, false));
    }
    
    private void applyPieceBonus(Player player) {
        switch (this.type) {
            case HELMET -> {
                // 暗視
                player.addEffect(new MobEffectInstance(MobEffects.NIGHT_VISION, 400, 0, false, false));
            }
            case CHESTPLATE -> {
                // 反射ダメージは別途hurt時に処理
            }
            case LEGGINGS -> {
                // 移動速度UP
                player.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 40, 0, false, false));
            }
            case BOOTS -> {
                // 落下ダメージ無効はArmorItem側で処理
            }
        }
    }
    
    @Override
    public void appendHoverText(ItemStack stack, @Nullable Level level, List<Component> tooltip, TooltipFlag flag) {
        super.appendHoverText(stack, level, tooltip, flag);
        TooltipHelper.addBlank(tooltip);
        TooltipHelper.addHeader(tooltip, ChatFormatting.DARK_PURPLE, "tooltip.aster_risk.eclipse_armor.header");
        switch (this.type) {
            case HELMET -> TooltipHelper.addStat(tooltip, ChatFormatting.GRAY, "tooltip.aster_risk.eclipse_armor.bonus_helmet");
            case CHESTPLATE -> TooltipHelper.addStat(tooltip, ChatFormatting.GRAY, "tooltip.aster_risk.eclipse_armor.bonus_chestplate");
            case LEGGINGS -> TooltipHelper.addStat(tooltip, ChatFormatting.GRAY, "tooltip.aster_risk.eclipse_armor.bonus_leggings");
            case BOOTS -> TooltipHelper.addStat(tooltip, ChatFormatting.GRAY, "tooltip.aster_risk.eclipse_armor.bonus_boots");
        }
        TooltipHelper.addDescription(tooltip, "tooltip.aster_risk.eclipse_armor.set_bonus");
        TooltipHelper.addDescription(tooltip, "tooltip.aster_risk.eclipse_armor.set_meteorite");
        TooltipHelper.addDescription(tooltip, "tooltip.aster_risk.eclipse_armor.set_void");
    }
    
    @Override
    public boolean isFoil(ItemStack stack) {
        return true;
    }
}
